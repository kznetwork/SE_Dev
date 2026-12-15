"""Submit a label CLI request, approve its design, and verify generated changes."""

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

from automation import agent
from automation.verify import digest, failure_id, make_test, snapshot, test_candidate


ROOT = Path(__file__).resolve().parent
VERIFY = "python -B -m unittest discover -s tests -v"


def serialize(data):
  return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def read(path):
  return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, content):
  """Replace one file atomically, including on Windows."""
  with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
    temp.write(content.encode("utf-8"))
  try:
    os.replace(temp.name, path)
  finally:
    Path(temp.name).unlink(missing_ok=True)


@contextmanager
def locked(root):
  # The OS releases the lock if the controller exits unexpectedly.
  with (root / "changes" / ".loop.lock").open("a+b") as handle:
    handle.seek(0)
    try:
      if os.name == "nt":
        import msvcrt
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
      else:
        import fcntl
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as exc:
      raise RuntimeError("다른 요청을 처리 중입니다. 잠시 후 다시 실행하세요.") from exc
    yield


def timestamp():
  return datetime.now(timezone.utc).isoformat(timespec="seconds")


def next_id(root):
  numbers = [int(p.stem[4:]) for p in (root / "changes").glob("REQ-*.*")
             if re.fullmatch(r"REQ-\d+", p.stem)]
  return f"REQ-{max(numbers, default=0) + 1:03d}"


def plan_path(root, state):
  return root / "docs" / f"design-{state['id']}-v{state['version']}.json"


def save(root, state, status, message):
  state["status"] = status
  state["history"].append({"time": timestamp(), "status": status, "message": message})
  name = state["id"]
  write(root / "changes" / f"{name}.json", serialize(state))
  lines = [
    f"# {name} 작업 기록", "", state["request"], "", f"현재 상태 · {status}", "",
    f"[실행 기록과 검증 출력]({name}.json)", "",
  ]
  if state.get("hash"):
    lines.extend([
      f"[설계 v{state['version']}](../docs/{plan_path(root, state).name})",
      "", f"SHA-256 `{state['hash']}`", "",
    ])
  lines.extend(["## 진행 이력", ""])
  for event in state["history"]:
    lines.append(f"- {event['time']} · {event['status']} · {event['message']}")
  if state.get("results"):
    lines.extend(["", "## 최근 검증", "", f"`{VERIFY}`", "", "```text",
                  state["results"][-1]["output"], "```"])
  write(root / "changes" / f"{name}.md", "\n".join(lines) + "\n")
  print(f"[{name}] {status} · {message}", flush=True)


def register_docs(root, state, plan):
  name = state["id"]
  title = f"## {name} 설계 v{state['version']}"
  link = f"[작업 기록](../changes/{name}.md) · [승인 대상 설계]({plan_path(root, state).name})"
  examples = "\n".join(
    f"- `{json.dumps(c['args'], ensure_ascii=False)}` → `{json.dumps(c['expected'], ensure_ascii=False)}`"
    for c in plan["cases"]
  )
  for filename, text in [
    ("requirements.md", state["request"] + "\n\n" + examples),
    ("design.md", plan["approach"] + f"\n\n검증 명령은 `{VERIFY}`이다."),
  ]:
    path = root / "docs" / filename
    existing = path.read_text(encoding="utf-8")
    if title not in existing.splitlines():
      write(path, f"{existing.rstrip()}\n\n{title}\n\n{text}\n\n{link}\n")


def load_plan(root, state):
  path = plan_path(root, state)
  if digest(path.read_bytes()) != state["hash"]:
    raise ValueError("설계 파일이 변경되었습니다. revise로 다시 설계하세요.")
  return read(path)


def show(root, state):
  print(f"{state['id']} · {state['status']} · {state['request']}")
  if state.get("hash"):
    plan = load_plan(root, state)
    print(f"설계 v{plan['version']} · {plan['approach']}")
    for case in plan["cases"]:
      print(f"  {case['args']} -> {case['expected']}")
    print("검증 명령 ·", VERIFY)
    if state["status"] == "승인 대기":
      print("위 설계를 승인하려면 다음 명령을 실행하세요.")
      print(f"python loop.py approve {state['id']} {state['hash']}")
  print("최근 기록 ·", state["history"][-1]["message"])
  print(f"상세 기록 · changes/{state['id']}.md")


def propose(root, state, config):
  save(root, state, "설계 중", "Codex에 설계와 검증 사례를 요청합니다.")
  target = config["targetFile"]
  base = snapshot(root)
  context = {
    "request": state["request"],
    "source": (root / target).read_text(encoding="utf-8"),
    "tests": {f: (root / f).read_text(encoding="utf-8") for f in base if f.startswith("tests/")},
    "requirements": (root / "docs/requirements.md").read_text(encoding="utf-8"),
  }
  plan = agent.design(config["model"], context, config["maxSeconds"])
  test = f"tests/test_{state['id'].lower().replace('-', '_')}.py"
  if test in base:
    raise ValueError(f"{test} 파일이 이미 있습니다.")
  plan.update({
    "requestId": state["id"], "projectId": state["projectId"], "version": state["version"],
    "target": target, "test": test, "base": base,
    "tasks": [{"task": state["request"], "acceptance": plan["cases"], "verify": VERIFY}],
  })
  content = serialize(plan)
  write(plan_path(root, state), content)
  register_docs(root, state, plan)
  state["hash"] = digest(content.encode("utf-8"))
  save(root, state, "승인 대기", "설계와 검증 사례를 저장했습니다.")
  show(root, state)

def publish(root, state, plan):
  changes = {
    plan["target"]: state["candidate"],
    plan["test"]: make_test(plan["cases"]),
  }
  expected = dict(plan["base"])
  expected.update({name: digest(text.encode("utf-8")) for name, text in changes.items()})
  # A resume may see one of the two previously verified files already in place.
  current = snapshot(root)
  for name in set(current) | set(expected):
    if current.get(name) not in (expected.get(name), plan["base"].get(name)):
      raise ValueError(f"기존 파일 변경 감지 · {name}")
    if name not in expected or (name not in current and name in plan["base"]):
      raise ValueError(f"검증 이후 파일 목록이 바뀌었습니다. {name}")
  for name, text in changes.items():
    if current.get(name) != expected[name]:
      write(root / name, text)
  if snapshot(root) != expected:
    raise ValueError("적용된 파일이 검증된 내용과 다릅니다.")
  state["verified"] = expected
  state.pop("candidate")
  save(root, state, "완료", f"검증 통과 · {plan['target']}, {plan['test']}")
  print(state["results"][-1]["output"])


def execute(root, state, config):
  plan = load_plan(root, state)
  if state.get("approved") != state["hash"]:
    raise ValueError("현재 설계에 대한 승인이 필요합니다.")
  if state.get("publishing"):
    publish(root, state, plan)
    return
  if snapshot(root) != plan["base"]:
    raise ValueError("설계 후 소스, 테스트 또는 설정이 바뀌었습니다. revise로 다시 설계하세요.")
  started = time.monotonic()

  def remaining():
    seconds = config["maxSeconds"] - (time.monotonic() - started)
    if seconds <= 0:
      raise TimeoutError("실행 시간 한도에 도달했습니다.")
    return seconds

  results = state["results"]
  if not results:
    state["candidate"] = (root / plan["target"]).read_text(encoding="utf-8")
    save(root, state, "검증 중", "승인된 사례로 현재 구현을 검사합니다.")
    initial = test_candidate(root, plan, state["candidate"], remaining)
    if initial["exit"] is None:
      raise ValueError("기존 소스 점검 실패 · " + initial["output"])
    results.append(initial)
    save(root, state, "검증 중", "기존 구현 통과" if initial["passed"] else "첫 검증 실패 · AI에 전달")
  while not results[-1]["passed"]:
    if state["attempts"] >= config["maxAttempts"]:
      raise ValueError("최대 시도 횟수에 도달했습니다. 설계를 검토하세요.")
    limit = config["maxIdenticalFailures"]
    if len(results) > limit and len({failure_id(r) for r in results[-limit:]}) == 1:
      raise ValueError("같은 실패가 반복되었습니다. 설계를 검토하세요.")
    state["attempts"] += 1
    number = state["attempts"]
    save(root, state, "구현 중", f"{number}회차 · Codex에 실패 출력과 구현을 전달합니다.")
    reply = agent.implement(config["model"], {
      "request": plan["tasks"][0]["task"],
      "approach": plan["approach"], "cases": plan["cases"],
      "current_source": state["candidate"], "failure": results[-1]["output"],
      "existing_tests": {f: (root / f).read_text(encoding="utf-8")
                         for f in plan["base"] if f.startswith("tests/")},
    }, remaining())
    state["candidate"] = reply["source"]
    result = test_candidate(root, plan, state["candidate"], remaining)
    results.append(result)
    label = "통과" if result["passed"] else "실패"
    save(root, state, "검증 중", f"{number}회차 {label} · {reply['reason']}")
  remaining()
  state["publishing"] = True
  save(root, state, "적용 중", "전체 테스트 통과 · 검증한 파일을 적용합니다.")
  publish(root, state, plan)


def get_state(root, name, settings):
  if not re.fullmatch(r"REQ-\d+", name):
    raise ValueError("요청 ID 형식은 REQ-002와 같습니다.")
  path = root / "changes" / f"{name}.json"
  if not path.is_file():
    raise ValueError(f"{name} 자동화 기록을 찾을 수 없습니다. changes 폴더를 확인하세요.")
  state = read(path)
  if state["id"] != name or state["projectId"] != settings["projectId"]:
    raise ValueError("요청 또는 프로젝트 ID가 다릅니다.")
  return state


def dispatch(root, args):
  settings = read(root / "loop.config.json")
  config = settings["execution"]
  if config["targetFile"] != "src/normalize_labels.py":
    raise ValueError("구현 대상은 src/normalize_labels.py입니다.")
  for key in ("maxAttempts", "maxIdenticalFailures", "maxSeconds"):
    if not isinstance(config[key], int) or config[key] < 1:
      raise ValueError(f"{key} 설정을 확인하세요.")
  if args.command == "submit":
    if not args.request.strip():
      raise ValueError("요구사항을 입력하세요.")
    state = {
      "id": next_id(root), "projectId": settings["projectId"], "version": 1,
      "request": args.request, "history": [], "attempts": 0, "results": [],
    }
    save(root, state, "접수", args.request)
  else:
    state = get_state(root, args.id, settings)
    if args.command == "show":
      show(root, state)
      return
    if state["status"] == "완료":
      show(root, state)
      return
    if args.command == "revise":
      if state.get("publishing"):
        raise ValueError("적용 중인 요청은 resume으로 복구하세요.")
      if not args.request.strip():
        raise ValueError("수정할 요구사항을 입력하세요.")
      state.update(request=args.request, version=state["version"] + 1, results=[], attempts=0)
      for key in ("hash", "approved", "candidate"):
        state.pop(key, None)
      save(root, state, "설계 변경", args.request)
    elif args.command == "approve":
      if state["status"] != "승인 대기" or args.sha256 != state.get("hash"):
        raise ValueError("승인 대기 상태와 설계 SHA-256을 확인하세요.")
      plan = load_plan(root, state)
      if snapshot(root) != plan["base"]:
        raise ValueError("작업 파일이 바뀌었습니다. revise로 다시 설계하세요.")
      state["approved"] = args.sha256
      save(root, state, "승인", f"설계 v{state['version']} · SHA-256 {args.sha256}")
    elif state["status"] == "승인 대기":
      show(root, state)
      return
  try:
    if state.get("approved"):
      execute(root, state, config)
    else:
      propose(root, state, config)
  except (Exception, KeyboardInterrupt) as exc:
    detail = "사용자가 중단했습니다." if isinstance(exc, KeyboardInterrupt) else str(exc)
    if isinstance(exc, subprocess.TimeoutExpired):
      detail = "실행 시간 한도에 도달했습니다."
    save(root, state, "중단", detail)
    raise RuntimeError(f"changes/{state['id']}.md에서 기록을 확인하세요.") from exc


def main():
  parser = argparse.ArgumentParser(description=__doc__)
  commands = parser.add_subparsers(dest="command", required=True)
  commands.add_parser("submit").add_argument("request")
  for name in ("show", "approve", "resume", "revise"):
    sub = commands.add_parser(name)
    sub.add_argument("id")
    if name == "approve":
      sub.add_argument("sha256")
    elif name == "revise":
      sub.add_argument("request")
  args = parser.parse_args()
  try:
    if args.command == "show":
      dispatch(ROOT, args)
    else:
      with locked(ROOT):
        dispatch(ROOT, args)
  except (OSError, KeyError, RuntimeError, ValueError) as exc:
    print(str(exc), file=sys.stderr)
    return 1
  return 0


if __name__ == "__main__":
  sys.exit(main())
