"""Offline checks for approval, revision, execution limits and validation feedback."""

from argparse import Namespace
from contextlib import redirect_stdout
from io import StringIO
import shutil
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import loop
from automation.agent import check_source
from automation.verify import make_test


class LoopTests(unittest.TestCase):
  def setUp(self):
    folder = tempfile.TemporaryDirectory()
    self.addCleanup(folder.cleanup)
    self.root = Path(folder.name)
    for name in ("changes", "docs", "src", "tests"):
      (self.root / name).mkdir()
    for name in ("loop.config.json", "normalize_labels.py", "docs/design.md", "docs/requirements.md"):
      shutil.copy(loop.ROOT / name, self.root / name)
    self.source = self.root / "src/normalize_labels.py"
    self.original = 'def normalize_labels(labels):\n  return labels\n\ndef main():\n  pass\n'
    self.source.write_bytes(self.original.encode())
    (self.root / "changes/REQ-001.md").touch()
    self.record = self.root / "changes/REQ-002.json"
    self.test = self.root / "tests/test_req_002.py"
    self.proposal = {
      "approach": "Sort only on request",
      "cases": [{"args": ["--sort", "b", "a"], "expected": ["a", "b"]}],
    }
    self.model = self.enter_patch("automation.agent.ask_codex")
    self.model.return_value = self.proposal.copy()
    self.call("submit")

  def enter_patch(self, name):
    context = patch(name)
    self.addCleanup(context.stop)
    return context.start()

  def call(self, command, sha=None):
    args = Namespace(command=command, id="REQ-002", request="sort on demand", sha256=sha)
    with redirect_stdout(StringIO()):
      loop.dispatch(self.root, args)
    return loop.read(self.record)

  def test_review_guards_implementation(self):
    first = loop.read(self.record)
    self.assertEqual(first["status"], "승인 대기")
    self.assertFalse(self.test.exists())
    self.assertEqual(self.call("resume")["status"], "승인 대기")
    with self.assertRaises(ValueError):
      self.call("approve", "incorrect")
    self.model.return_value = self.proposal.copy()
    second = self.call("revise")
    self.assertEqual(second["version"], 2)
    with self.assertRaises(ValueError):
      self.call("approve", first["hash"])
    self.source.write_bytes(b"# user edit")
    with self.assertRaises(ValueError):
      self.call("approve", second["hash"])
    self.assertEqual(self.source.read_bytes(), b"# user edit")

  def test_edited_design_cannot_be_approved(self):
    state = loop.read(self.record)
    loop.plan_path(self.root, state).write_bytes(b"{}")
    with self.assertRaises(ValueError):
      self.call("approve", state["hash"])
    self.assertFalse(self.test.exists())

  def test_failure_feedback_then_success(self):
    verify = self.enter_patch("loop.test_candidate")
    verify.side_effect = [
      {"passed": False, "exit": 1, "output": "missing option"},
      {"passed": False, "exit": 1, "output": "wrong order"},
      {"passed": True, "exit": 0, "output": "OK"},
    ]
    self.model.side_effect = [
      {"source": "# attempt 1", "reason": "first"},
      {"source": "# attempt 2", "reason": "second"},
    ]
    state = self.call("approve", loop.read(self.record)["hash"])
    self.assertEqual(state["status"], "완료")
    self.assertEqual(self.model.call_args.args[3]["failure"], "wrong order")
    self.assertEqual(self.model.call_args.args[3]["current_source"], "# attempt 1")
    self.assertEqual(self.source.read_bytes(), b"# attempt 2")
    self.assertEqual(self.test.read_bytes(), make_test(self.proposal["cases"]).encode())
    self.assertEqual(self.call("resume")["attempts"], 2)
    self.assertEqual(verify.call_count, 3)

  def test_repeated_failure_leaves_working_files_in_place(self):
    verify = self.enter_patch("loop.test_candidate")
    verify.side_effect = [
      {"passed": False, "exit": 1, "output": f"Ran 6 tests in {index}.0s\nFAILED"}
      for index in range(4)
    ]
    self.model.return_value = {"source": "# broken", "reason": "retry"}
    with self.assertRaises(RuntimeError):
      self.call("approve", loop.read(self.record)["hash"])
    state = loop.read(self.record)
    self.assertEqual((state["status"], state["attempts"]), ("중단", 3))
    self.assertEqual(self.source.read_bytes(), self.original.encode())
    self.assertFalse(self.test.exists())

  def test_network_failure_can_resume(self):
    self.model.side_effect = [RuntimeError("offline"), self.proposal.copy()]
    with self.assertRaises(RuntimeError):
      self.call("revise")
    self.assertEqual(self.call("resume")["status"], "승인 대기")
    self.assertFalse(self.test.exists())

  def test_code_checks(self):
    check_source((loop.ROOT / "src/normalize_labels.py").read_text(encoding="utf-8"))
    with self.assertRaises(ValueError):
      check_source(self.original + "import subprocess\n")


if __name__ == "__main__":
  unittest.main()
