"""Normalize labels while preserving the order of first occurrence."""

import argparse
from collections.abc import Iterable


def normalize_labels(labels: Iterable[str]) -> list[str]:
  """Trim and lowercase each label, keeping each result once, including ''."""
  return list(dict.fromkeys(label.strip().lower() for label in labels))


def main() -> None:
  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument("labels", nargs="*", help="Labels in input order")
  args = parser.parse_args()
  for label in normalize_labels(args.labels):
    print(label)


if __name__ == "__main__":
  main()
