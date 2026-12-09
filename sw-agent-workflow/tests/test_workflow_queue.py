import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from workflow_queue import INTERRUPTED_MESSAGE, QueueEntry, load_queue, save_queue


class QueueStorageTests(unittest.TestCase):
  def setUp(self):
    directory = TemporaryDirectory()
    self.addCleanup(directory.cleanup)
    self.path = Path(directory.name) / ".workflow-queue.json"

  def test_keep_completed_and_recover_interrupted(self):
    finished = QueueEntry("완료한 요청", "completed", {"tester": "completed"}, ["테스트 통과"])
    interrupted = QueueEntry("실행 중인 요청", "running", {"tester": "running"}, ["테스트 시작"])
    waiting = QueueEntry("새 요구사항")
    self.assertEqual(load_queue(self.path), [])
    save_queue(self.path, [finished, interrupted, waiting])

    loaded = load_queue(self.path)
    self.assertEqual(loaded[0], finished)
    self.assertEqual(loaded[1].status, "failed")
    self.assertEqual(loaded[1].stages, {"tester": "failed"})
    self.assertEqual(loaded[1].log, ["테스트 시작", INTERRUPTED_MESSAGE])
    self.assertEqual(loaded[2], waiting)

  def test_failed_replace_keeps_previous_results(self):
    finished = QueueEntry("완료한 요청", "completed")
    save_queue(self.path, [finished])
    with patch.object(Path, "replace", side_effect=PermissionError):
      with self.assertRaises(PermissionError):
        save_queue(self.path, [QueueEntry("새 요구사항")])

    self.assertEqual(load_queue(self.path), [finished])
    self.assertEqual(list(self.path.parent.iterdir()), [self.path])
