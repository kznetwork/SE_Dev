import json
import re
import subprocess
import unittest
from unittest.mock import patch

import workflow_runner as workflow


def codex_result(role, finished_agent=True):
  result = json.dumps({"status": "passed", "summary": f"{role} finished"})
  events = [
    {"type": "item.completed", "item": {
      "type": "collab_tool_call", "status": "completed",
      "tool": "spawn_agent", "receiver_thread_ids": ["worker"],
    }},
    {"type": "item.completed", "item": {
      "type": "collab_tool_call", "status": "completed", "tool": "wait",
      "agents_states": {"worker": {"status": "completed" if finished_agent else "running"}},
    }},
    {"type": "item.completed", "item": {"type": "agent_message", "text": result}},
    {"type": "turn.completed"},
  ]
  return subprocess.CompletedProcess([], 0, "\n".join(map(json.dumps, events)), "")


class WorkflowTests(unittest.TestCase):
  def simulate(self, wrong_on_first=0, wrong_on_retry=0, finished_agent=True):
    calls = []
    updates = []

    def run(command, timeout, prompt=None):
      if prompt:
        role = re.search(r"agent_type=(\w+)", prompt).group(1)
        calls.append(role)
        return codex_result(role, finished_agent=finished_agent)
      if "dist/shipping.pyz" in command:
        amount = int(command[-1])
        wrong_amount = wrong_on_first if calls.count("tester") == 1 else wrong_on_retry
        fee = 3000 if amount < 50_000 or amount == wrong_amount else 0
        return subprocess.CompletedProcess(command, 0, f"{fee}\n", "")
      return subprocess.CompletedProcess(command, 0, "OK\n", "")

    with patch.object(workflow, "_codex_command", return_value=["codex"]), patch.object(workflow, "_run", side_effect=run):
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

  def test_do_not_review_deployment_when_reverification_fails(self):
    calls, _, error = self.simulate(wrong_on_first=50_000, wrong_on_retry=50_001)
    self.assertIsNotNone(error)
    self.assertNotIn("deployer", calls)

  def test_do_not_complete_without_waiting_for_subagent(self):
    calls, updates, error = self.simulate(finished_agent=False)
    self.assertIsNotNone(error)
    self.assertEqual(calls, ["analyst_designer"])
    self.assertFalse(any(status == "completed" for _, status, _ in updates))
