import json
from contextlib import suppress
from dataclasses import asdict, dataclass, field
from pathlib import Path
from tempfile import NamedTemporaryFile


ENTRY_STATES = {"pending", "running", "completed", "failed"}
STAGE_STATES = ENTRY_STATES | {"skipped"}
ENTRY_FIELDS = {"requirement", "status", "stages", "log"}
INTERRUPTED_MESSAGE = "이전 실행이 중단되었습니다. 작업 시작을 눌러 다시 시도할 수 있습니다."


@dataclass
class QueueEntry:
  requirement: str
  status: str = "pending"
  stages: dict[str, str] = field(default_factory=dict)
  log: list[str] = field(default_factory=list)


def load_queue(path: Path) -> list[QueueEntry]:
  try:
    with path.open(encoding="utf-8") as file:
      data = json.load(file)
  except FileNotFoundError:
    return []
  except ValueError as error:
    raise ValueError("저장한 요구사항 목록을 읽을 수 없습니다.") from error

  if not isinstance(data, list):
    raise ValueError("저장한 요구사항 목록의 형식이 올바르지 않습니다.")

  entries = []
  for index, item in enumerate(data, start=1):
    if not isinstance(item, dict) or item.keys() != ENTRY_FIELDS:
      raise ValueError(f"저장한 요구사항 {index}번 항목의 형식이 올바르지 않습니다.")
    requirement = item["requirement"]
    status = item["status"]
    stages = item["stages"]
    log = item["log"]
    if (
      not isinstance(requirement, str)
      or not requirement.strip()
      or not isinstance(status, str)
      or status not in ENTRY_STATES
      or not isinstance(stages, dict)
      or any(not isinstance(state, str) or state not in STAGE_STATES for state in stages.values())
      or not isinstance(log, list)
      or any(not isinstance(message, str) for message in log)
    ):
      raise ValueError(f"저장한 요구사항 {index}번 항목의 형식이 올바르지 않습니다.")
    if status == "running":
      status = "failed"
      stages = {stage: "failed" if state == "running" else state for stage, state in stages.items()}
      log.append(INTERRUPTED_MESSAGE)
    entries.append(QueueEntry(requirement, status, stages, log))
  return entries


def save_queue(path: Path, entries: list[QueueEntry]) -> None:
  temporary = None
  try:
    with NamedTemporaryFile(
      mode="w", encoding="utf-8", newline="\n", dir=path.parent,
      prefix=f"{path.name}.", suffix=".tmp", delete=False,
    ) as file:
      temporary = Path(file.name)
      json.dump([asdict(entry) for entry in entries], file, ensure_ascii=False, indent=2)
      file.write("\n")
    temporary.replace(path)
  finally:
    if temporary is not None:
      with suppress(OSError):
        temporary.unlink(missing_ok=True)
