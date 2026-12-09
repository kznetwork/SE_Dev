import json
import subprocess
from pathlib import Path
from queue import Empty, Queue
from tempfile import TemporaryFile
from threading import Thread
from time import monotonic


class CodexProtocolError(RuntimeError):
  pass


def _read_messages(stdout, inbox: Queue) -> None:
  try:
    for line in stdout:
      if line.strip():
        inbox.put(json.loads(line))
  except (ValueError, OSError) as error:
    inbox.put(error)
  finally:
    inbox.put(None)


def _stop_server(server: subprocess.Popen) -> None:
  try:
    server.stdin.close()
  except OSError:
    pass
  try:
    server.wait(timeout=2)
  except subprocess.TimeoutExpired:
    server.kill()
    server.wait()
  server.stdout.close()


def run_codex_turn(
  codex: list[str], project: Path, mode: str, prompt: str, schema: dict, timeout: int,
) -> list[dict]:
  with TemporaryFile() as stderr:
    try:
      server = subprocess.Popen(
        [*codex, "app-server", "--listen", "stdio://"],
        cwd=project,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=stderr,
        encoding="utf-8",
        errors="replace",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
      )
    except OSError as error:
      raise CodexProtocolError(f"Codex App Server를 시작하지 못했습니다. {error}") from error

    inbox = Queue()
    reader = Thread(target=_read_messages, args=(server.stdout, inbox), daemon=True)
    reader.start()
    try:
      try:
        return _exchange(server, inbox, project, mode, prompt, schema, timeout)
      finally:
        _stop_server(server)
    except CodexProtocolError as error:
      end = stderr.seek(0, 2)
      stderr.seek(max(0, end - 1600))
      detail = stderr.read().decode("utf-8", errors="replace").strip()
      if detail and detail not in str(error):
        raise CodexProtocolError(f"{error}\n{detail}") from error
      raise


def _exchange(server, inbox, project, mode, prompt, schema, timeout) -> list[dict]:
  deadline = monotonic() + timeout
  notifications = []

  def send(message: dict) -> None:
    try:
      server.stdin.write(json.dumps(message) + "\n")
      server.stdin.flush()
    except OSError as error:
      raise CodexProtocolError("Codex App Server로 요청을 보내지 못했습니다.") from error

  def receive() -> dict:
    remaining = deadline - monotonic()
    try:
      if remaining <= 0:
        raise Empty
      message = inbox.get(timeout=remaining)
    except Empty as error:
      raise CodexProtocolError(f"Codex가 제한 시간({timeout}초) 안에 응답하지 않았습니다.") from error
    if message is None:
      raise CodexProtocolError("Codex App Server가 완료 응답을 보내기 전에 종료했습니다.")
    if not isinstance(message, dict):
      raise CodexProtocolError("Codex App Server의 JSON-RPC 메시지를 해석하지 못했습니다.")
    if "method" in message and "id" in message:
      raise CodexProtocolError(f"Codex가 대화형 응답을 요구했습니다. ({message['method']})")
    return message

  def request(request_id: int, method: str, params: dict) -> dict:
    send({"id": request_id, "method": method, "params": params})
    while True:
      message = receive()
      if message.get("id") == request_id:
        error = message.get("error")
        if error:
          detail = error.get("message", error) if isinstance(error, dict) else error
          raise CodexProtocolError(f"Codex {method} 실패. {detail}")
        if isinstance(message.get("result"), dict):
          return message["result"]
        raise CodexProtocolError(f"Codex {method} 응답에 결과가 없습니다.")
      if "method" in message:
        notifications.append(message)

  request(1, "initialize", {"clientInfo": {"name": "shipping_workflow", "version": "1.0"}})
  send({"method": "initialized", "params": {}})
  thread = request(2, "thread/start", {"cwd": str(project), "sandbox": mode, "approvalPolicy": "never"})
  thread_id = (thread.get("thread") or {}).get("id")
  if not thread_id:
    raise CodexProtocolError("Codex가 프로젝트의 작업 스레드를 열지 못했습니다.")

  turn = request(3, "turn/start", {
    "threadId": thread_id,
    "input": [{"type": "text", "text": prompt}],
    "outputSchema": schema,
  })
  turn_id = (turn.get("turn") or {}).get("id")
  if not turn_id:
    raise CodexProtocolError("Codex가 작업 단계 ID를 반환하지 않았습니다.")

  result = []
  pending = iter(notifications)
  while True:
    message = next(pending, None)
    if message is None:
      message = receive()
    method = message.get("method")
    params = message.get("params") or {}
    if params.get("threadId") != thread_id:
      continue
    if method == "turn/completed" and (params.get("turn") or {}).get("id") == turn_id:
      result.append(message)
      return result
    if method in {"item/started", "item/completed", "error"} and params.get("turnId") == turn_id:
      result.append(message)
