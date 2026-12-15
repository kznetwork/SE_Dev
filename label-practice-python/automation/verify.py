"""Build tests from approved examples and check candidates in an isolated working copy."""

from hashlib import sha256
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from automation.agent import check_source


def digest(data):
  return sha256(data).hexdigest()


def snapshot(root):
  files = [root / "normalize_labels.py", root / "loop.config.json"]
  for folder in ("src", "tests"):
    files.extend(sorted((root / folder).rglob("*.py")))
  return {p.relative_to(root).as_posix(): digest(p.read_bytes()) for p in files}


def make_test(cases):
  lines = "\n".join(f"  ({case['args']!r}, {case['expected']!r})," for case in cases)
  return f'''"""CLI examples from the approved request."""

import os
from pathlib import Path
import subprocess
import sys
import unittest

CASES = [
{lines}
]


class ApprovedExamples(unittest.TestCase):
  def test_cli(self):
    for script in ("normalize_labels.py", "src/normalize_labels.py"):
      for args, expected in CASES:
        with self.subTest(script=script, args=args):
          result = subprocess.run(
            [sys.executable, "-B", script, *args],
            cwd=Path(__file__).resolve().parents[1],
            env=dict(os.environ, PYTHONUTF8="1"),
            encoding="utf-8",
            capture_output=True,
            timeout=30,
          )
          self.assertEqual(result.returncode, 0, result.stderr)
          self.assertEqual(result.stdout.splitlines(), expected)
'''


def test_candidate(root, plan, source, remaining):
  try:
    check_source(source)
  except (SyntaxError, ValueError) as exc:
    return {"passed": False, "exit": None, "output": str(exc)}
  with tempfile.TemporaryDirectory() as directory:
    work = Path(directory)
    for name in plan["base"]:
      if name.endswith(".py"):
        (work / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, work / name)
    (work / plan["target"]).write_bytes(source.encode("utf-8"))
    (work / plan["test"]).write_bytes(make_test(plan["cases"]).encode("utf-8"))
    result = subprocess.run(
      [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
      cwd=work, capture_output=True, encoding="utf-8", errors="replace",
      env=dict(os.environ, PYTHONUTF8="1"), timeout=remaining(),
    )
    output = (result.stdout + result.stderr).replace(directory, "<project>").strip()
    passed = result.returncode == 0 and Path(plan["test"]).stem in output and output.endswith("OK")
    return {"passed": passed, "exit": result.returncode, "output": output[-8000:]}


def failure_id(result):
  message = re.sub(r"Ran (\d+) tests? in [\d.]+s", r"Ran \1 tests", result["output"])
  return digest(message.encode("utf-8"))
