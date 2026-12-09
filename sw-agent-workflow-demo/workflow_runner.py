import json
import platform
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from tempfile import TemporaryDirectory


DEFAULT_REQUIREMENT = "배송비 계산기에 50,000원 이상 무료 배송을 추가해 줘."
PROJECT = Path(__file__).resolve().parent
BOUNDARY_AMOUNTS = (49_999, 50_000, 50_001)
RESULT_SCHEMA = {
  "type": "object",
  "properties": {
    "status": {"type": "string", "enum": ["passed", "failed"]},
    "summary": {"type": "string"},
  },
  "required": ["status", "summary"],
  "additionalProperties": False,
}
PHASE_TASKS = {
  "analyst_designer": "기존 동작을 분석하고 검증 가능한 수용 기준과 영향 범위를 반환한다.",
  "implementer": "수용 기준과 전달된 수정 근거에 따라 shipping.py를 수정하고 결과를 반환한다.",
  "tester": (
    "tests/test_shipping.py에 필요한 수용 테스트를 작성한다. "
    "49,999원, 50,000원, 50,001원과 잘못된 입력을 검증하고 결과를 반환한다."
  ),
  "debugger": "실패 명령, 출력과 기존 코드를 읽어 원인, 수정 대상과 재검증 방법을 반환한다.",
  "reviewer": "shipping.py와 tests/test_shipping.py의 변경을 수용 기준과 대조한다. 해결할 결함이 있으면 failed를 반환한다.",
  "deployer": "빌드 산출물과 검증 결과로 배포 준비를 평가하고, 스모크 테스트와 롤백 계획을 반환한다.",
}
Report = Callable[[str, str, str], None]


class WorkflowError(RuntimeError):
  pass


def _codex_command() -> list[str]:
  if sys.platform == "win32":
    npm_launcher = shutil.which("codex.cmd")
    if npm_launcher:
      scope = Path(npm_launcher).parent / "node_modules" / "@openai"
      architecture = "arm64" if platform.machine().lower() == "arm64" else "x64"
      native_package = f"codex-win32-{architecture}"
      for package_root in (scope, scope / "codex" / "node_modules" / "@openai"):
        executable = next((package_root / native_package).glob("vendor/*/bin/codex.exe"), None)
        if executable:
          return [str(executable)]
    executable = shutil.which("codex.exe")
  else:
    executable = shutil.which("codex")
  if not executable:
    raise WorkflowError("Codex CLI를 찾을 수 없습니다. 설치 후 PATH와 로그인 상태를 확인하세요.")
  return [executable]


def _run(command: list[str], timeout: int, prompt: str | None = None) -> subprocess.CompletedProcess:
  try:
    return subprocess.run(
      command,
      cwd=PROJECT,
      input=prompt,
      stdin=subprocess.DEVNULL if prompt is None else None,
      capture_output=True,
      encoding="utf-8",
      errors="replace",
      timeout=timeout,
      creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
  except subprocess.TimeoutExpired as error:
    raise WorkflowError(f"명령이 제한 시간({timeout}초) 안에 끝나지 않았습니다.") from error
  except OSError as error:
    raise WorkflowError(f"명령을 시작할 수 없습니다. {error}") from error


def _phase_result(process: subprocess.CompletedProcess) -> tuple[bool, str]:
  spawned = set()
  waited = set()
  final_text = ""
  turn_finished = False
  error_message = ""
  for line in process.stdout.splitlines():
    try:
      event = json.loads(line)
    except json.JSONDecodeError:
      continue
    event_type = event.get("type")
    if event_type in {"error", "turn.failed"}:
      error_message = event.get("message") or event.get("error", {}).get("message", "")
    elif event_type == "turn.completed":
      turn_finished = True
    elif event_type == "item.completed":
      item = event["item"]
      if item["type"] == "agent_message":
        final_text = item["text"]
      elif item["type"] == "collab_tool_call" and item["status"] == "completed":
        if item["tool"] == "spawn_agent":
          spawned.update(item["receiver_thread_ids"])
        elif item["tool"] == "wait":
          waited.update(
            agent_id for agent_id, state in item.get("agents_states", {}).items()
            if state.get("status") == "completed"
          )

  if process.returncode or not turn_finished:
    detail = error_message or process.stderr.strip() or "완료 이벤트를 받지 못했습니다."
    raise WorkflowError(f"Codex 실행 실패 (종료 코드 {process.returncode})\n{detail[-1600:]}")
  if len(spawned) != 1 or not spawned.issubset(waited):
    raise WorkflowError("Codex에서 서브에이전트 한 개의 호출과 완료를 확인하지 못했습니다. CLI 로그인 상태와 프로젝트 신뢰 설정을 확인하세요.")
  try:
    result = json.loads(final_text)
  except json.JSONDecodeError as error:
    raise WorkflowError("Codex의 최종 단계 결과를 읽을 수 없습니다.") from error
  if not isinstance(result, dict) or result.get("status") not in {"passed", "failed"}:
    raise WorkflowError("Codex의 최종 단계 상태가 올바르지 않습니다.")
  summary = result.get("summary")
  if not isinstance(summary, str) or not summary.strip():
    raise WorkflowError("Codex의 최종 단계 결과에 작업 요약이 없습니다.")
  return result["status"] == "passed", summary


def _invoke_phase(
  codex: list[str], schema: Path, role: str, requirement: str, context: str, report: Report,
) -> tuple[bool, str]:
  report(role, "running", f"{role} 서브에이전트에 위임합니다.")
  writable = role in {"implementer", "tester"}
  mode = "workspace-write" if writable else "read-only"
  scope = {
    "implementer": "shipping.py만 수정할 수 있다. 테스트와 워크플로 파일은 보존한다.",
    "tester": "tests/test_shipping.py만 수정할 수 있다. 배송비 코드와 워크플로 파일은 보존한다.",
  }.get(role, "파일 변경 없이 결과를 보고한다.")
  prompt = (
    "You are the coordinator for one phase of a shipping calculator workflow. "
    f"Spawn exactly one project custom subagent with agent_type={role} and wait for its completed result. "
    "Use the named custom agent, pass the task, scope, requirement and context below, and do not replace it "
    "with a built-in role or call another subagent. The desktop application coordinates later phases. "
    "Keep the scope limited to this local shipping example. Do not push, deploy, or invoke external tools. "
    "Report the actual phase outcome using the output schema, with a Korean summary of work and evidence.\n"
    + json.dumps(
      {"task": PHASE_TASKS[role], "scope": scope, "requirement": requirement, "context": context},
      ensure_ascii=False,
    )
  )
  try:
    process = _run(
      [*codex, "exec", "--json", "--sandbox", mode, "--skip-git-repo-check",
       "--output-schema", str(schema), "-"],
      timeout=480,
      prompt=prompt,
    )
    return _phase_result(process)
  except WorkflowError as error:
    report(role, "failed", str(error))
    raise


def _local_check(arguments: list[str]) -> tuple[bool, str]:
  try:
    process = _run([sys.executable, "-B", *arguments], timeout=60)
  except WorkflowError as error:
    return False, f"python {' '.join(arguments)}\n{error}"
  output = "\n".join(part.strip() for part in (process.stdout, process.stderr) if part.strip())
  return process.returncode == 0, f"python {' '.join(arguments)} (종료 {process.returncode})\n{output}"


def _verify(requirement: str) -> tuple[bool, str]:
  passed, tests = _local_check(["-m", "unittest", "discover", "-s", "tests", "-v"])
  if not passed:
    return False, tests

  outputs = [tests]
  expected = (3000, 0, 0) if requirement.rstrip(".") == DEFAULT_REQUIREMENT.rstrip(".") else None
  for index, amount in enumerate(BOUNDARY_AMOUNTS):
    passed, result = _local_check(["dist/shipping.pyz", str(amount)])
    outputs.append(result)
    fee = result.splitlines()[-1]
    if not passed or not fee.isdecimal() or (expected and int(fee) != expected[index]):
      if expected:
        outputs.append(f"{amount:,}원의 기대 배송비는 {expected[index]:,}원입니다.")
      return False, "\n".join(outputs)
  return True, "\n".join(outputs)


def run_workflow(requirement: str, report: Report) -> None:
  requirement = requirement.strip()
  if not requirement:
    raise WorkflowError("요구사항을 입력하세요.")
  codex = _codex_command()
  with TemporaryDirectory(prefix="shipping-workflow-") as directory:
    schema = Path(directory) / "phase.json"
    schema.write_text(json.dumps(RESULT_SCHEMA), encoding="utf-8")

    def phase(role: str, context: str) -> tuple[bool, str]:
      return _invoke_phase(codex, schema, role, requirement, context, report)

    def finish(role: str, passed: bool, summary: str) -> bool:
      report(role, "completed" if passed else "failed", summary)
      return passed

    passed, design = phase("analyst_designer", "")
    if not finish("analyst_designer", passed, design):
      raise WorkflowError("수용 기준을 정리하지 못했습니다.")

    correction = ""
    for attempt in range(2):
      passed, implementation = phase("implementer", f"{design}\n{correction}")
      if passed:
        passed, build = _local_check(["build.py"])
        implementation = f"{implementation}\n{build}"
      if finish("implementer", passed, implementation):
        passed, testing = phase("tester", f"{design}\n{implementation}")
        if passed:
          passed, verification = _verify(requirement)
          testing = f"{testing}\n{verification}"
        if finish("tester", passed, testing):
          passed, review = phase("reviewer", f"{design}\n{implementation}\n{testing}")
          if finish("reviewer", passed, review):
            break
          failure = review
        else:
          failure = testing
      else:
        failure = implementation

      if attempt:
        raise WorkflowError("수정 후 재검증에 실패했습니다. 단계별 로그에서 원인을 확인하세요.")
      passed, diagnosis = phase("debugger", f"{design}\n{failure}")
      if not finish("debugger", passed, diagnosis):
        raise WorkflowError("디버깅에서 수정 방향을 확인하지 못했습니다.")
      correction = f"실패한 결과와 담당 에이전트의 수정 방향\n{failure}\n{diagnosis}"
    if not correction:
      report("debugger", "skipped", "빌드와 테스트, 리뷰가 통과했습니다.")
    passed, release = phase("deployer", f"{implementation}\n{testing}\n{review}")
    if not finish("deployer", passed, release):
      raise WorkflowError("배포 준비 검토에서 해결할 항목이 있습니다.")
