from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile


def main() -> None:
  project_root = Path(__file__).resolve().parent
  source = project_root / "shipping.py"
  artifact = project_root / "dist" / "shipping.pyz"

  compile(source.read_bytes(), str(source), "exec")
  artifact.parent.mkdir(exist_ok=True)
  with TemporaryDirectory(dir=artifact.parent) as staging_directory:
    staged_artifact = Path(staging_directory) / artifact.name
    with ZipFile(staged_artifact, "w", compression=ZIP_DEFLATED) as archive:
      archive.write(source, arcname="__main__.py")
    staged_artifact.replace(artifact)

  print(artifact)


if __name__ == "__main__":
  main()
