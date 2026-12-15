from pathlib import Path
import subprocess
import sys
import unittest

from normalize_labels import normalize_labels


class NormalizeLabelsTests(unittest.TestCase):
  def test_original_order_case(self):
    self.assertEqual(normalize_labels(["  Beta ", "ALPHA", " beta"]), ["beta", "alpha"])

  def test_empty_input(self):
    self.assertEqual(normalize_labels([]), [])

  def test_blank_labels_are_kept_once(self):
    self.assertEqual(normalize_labels(["A", " \t", "", "B", "\n"]), ["a", "", "b"])

  def test_preserves_internal_whitespace_and_punctuation(self):
    labels = ["  서울  DEV!\t", "서울  dev!", "서울 dev!"]
    self.assertEqual(normalize_labels(labels), ["서울  dev!", "서울 dev!"])

  def test_cli_entry_points(self):
    project_root = Path(__file__).resolve().parents[1]
    for script in ("normalize_labels.py", "src/normalize_labels.py"):
      with self.subTest(script=script):
        result = subprocess.run(
          [sys.executable, "-B", script, "  Beta ", "ALPHA", " beta"],
          cwd=project_root,
          capture_output=True,
          text=True,
          check=True,
        )
        self.assertEqual(result.stdout.splitlines(), ["beta", "alpha"])


if __name__ == "__main__":
  unittest.main()
