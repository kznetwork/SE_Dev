import json
import re
import subprocess
import unittest
from unittest.mock import patch

import workflow_runner as workflow


def codex_result(role, finished_agent=True, completion_id="worker"):
  result = json.dumps({"status": "passed", "summary": f"{role} finished"})
  items = [
    {"type": "subAgentActivity", "kind": "started", "agentThreadId": "worker"},
    {"type": "collabAgentToolCall", "status": "completed", "tool": "wait",
     "receiverThreadIds": [], "agentsStates": {}},
  ]
  if finished_agent:
    items.append({"type": "subAgentActivity", "kind": "completed", "agentThreadId": completion_id})
  items.append({"type": "agentMessage", "phase": "final_answer", "text": result})
  return [
    *({"method": "item/completed", "params": {"item": item}} for item in items),
    {"method": "turn/completed", "params": {"turn": {"status": "completed"}}},
  ]


class WorkflowTests(unittest.TestCase):
  def simulate(self, wrong_on_first=0, wrong_on_retry=0, finished_agent=True, smoke_stderr=""):
    calls = []
    updates = []

    def run_turn(codex, project, mode, prompt, schema, timeout):
      role = re.search(r"agent_type=(\w+)", prompt).group(1)
      calls.append(role)
      return codex_result(role, finished_agent=finished_agent)

    def run(command, timeout):
      if "dist/shipping.pyz" in command:
        amount = int(command[-1])
        wrong_amount = wrong_on_first if calls.count("tester") == 1 else wrong_on_retry
        fee = 3000 if amount < 50_000 or amount == wrong_amount else 0
        return subprocess.CompletedProcess(command, 0, f"{fee}\n", smoke_stderr)
      return subprocess.CompletedProcess(command, 0, "OK\n", "")

    with (
      patch.object(workflow, "_codex_command", return_value=["codex"]),
      patch.object(workflow, "run_codex_turn", side_effect=run_turn),
      patch.object(workflow, "_run", side_effect=run),
    ):
      try:
        workflow.run_workflow(workflow.DEFAULT_REQUIREMENT, lambda *parts: updates.append(parts))
      except workflow.WorkflowError as error:
        return calls, updates, str(error)
    return calls, updates, None

  def test_complete_in_order_and_skip_debugger(self):
    calls, updates, error = self.simulate()
    self.assertIsNone(error)
    self.assertEqual(calls, ["analyst_designer", "implementer", "tester", "reviewer", "deployer"])
    self.assertEqual([stage for stage, status, _ in updates if status == "completed"], calls)
    self.assertIn(("debugger", "skipped"), [(stage, status) for stage, status, _ in updates])

  def test_repair_and_verify_boundary_again(self):
    calls, updates, error = self.simulate(wrong_on_first=50_000)
    self.assertIsNone(error)
    self.assertEqual(
      calls, ["analyst_designer", "implementer", "tester", "debugger", "implementer", "tester", "reviewer", "deployer"],
    )
    tester_updates = [status for stage, status, _ in updates if stage == "tester"]
    self.assertEqual(tester_updates, ["running", "failed", "running", "completed"])

  def test_fee_is_read_from_stdout_while_stderr_is_kept_in_log(self):
    warning = "Test warning from stderr"
    calls, updates, error = self.simulate(smoke_stderr=warning)
    self.assertIsNone(error)
    self.assertNotIn("debugger", calls)
    testing = next(message for stage, status, message in updates if (stage, status) == ("tester", "completed"))
    self.assertIn(warning, testing)

  def test_do_not_review_deployment_when_reverification_fails(self):
    calls, _, error = self.simulate(wrong_on_first=50_000, wrong_on_retry=50_001)
    self.assertIsNotNone(error)
    self.assertNotIn("deployer", calls)

  def test_do_not_complete_without_waiting_for_subagent(self):
    calls, updates, error = self.simulate(finished_agent=False)
    self.assertIsNotNone(error)
    self.assertEqual(calls, ["analyst_designer"])
    self.assertFalse(any(status == "completed" for _, status, _ in updates))

  def test_unrelated_subagent_completion_does_not_count(self):
    with self.assertRaises(workflow.WorkflowError):
      workflow._phase_result(codex_result("analyst_designer", completion_id="unrelated"))

  def test_legacy_collab_call_still_confirms_completion(self):
    v2 = codex_result("analyst_designer")
    legacy = [
      {"type": "collabAgentToolCall", "status": "completed", "tool": "spawnAgent",
       "receiverThreadIds": ["worker"]},
      {"type": "collabAgentToolCall", "status": "completed", "tool": "wait",
       "agentsStates": {"worker": {"status": "completed"}}},
    ]
    events = [{"method": "item/completed", "params": {"item": item}} for item in legacy] + v2[-2:]
    self.assertEqual(workflow._phase_result(events), (True, "analyst_designer finished"))
