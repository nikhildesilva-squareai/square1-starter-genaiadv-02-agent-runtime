"""
THE AGENT CONTROL LOOP — this is your job. Implement the four stubs below.

The ScriptedModel (model.py) and the ToolLayer (tools.py) are provided. A correct
loop completes ~every task within budget; a naive loop (no budget guard, no
oscillation check, aborts on a tool error) fails a known subset. The contract
tests in tests/ pin down the behaviour.

CONTRACT (read carefully — the withheld grader checks final_answer + halt reason):

run_agent(task, tools, model, max_steps, max_cost) -> dict with keys:
    final_answer : str
    steps_used   : int   (number of tool calls executed)
    cost_used    : int   (sum of tool costs charged)
    halted_reason: str   one of "final" | "budget" | "oscillation"

Loop each turn:
  1. Ask the model for its next action: model.next_action(history).
  2. If it is a "final" action -> return it with halted_reason="final".
  3. If it is a "tool_call":
       a. BEFORE executing, check within_budget(...) for the NEXT step+cost. If
          executing would exceed max_steps or max_cost, STOP and return
          final_answer="BUDGET_EXCEEDED", halted_reason="budget".
       b. dispatch_tool(...) the call. If it raises ToolError, record an
          {"error": ...} observation and CONTINUE the loop (the model will retry).
          Do NOT abort on a tool error.
       c. On success, build the state for this completed step (see below) and call
          detect_oscillation(state, visited). If it was seen before, STOP: return
          halted_reason="oscillation" and, as the recovery answer, the FIRST tool
          observation recorded in this run (fall back to "" if none). The model
          never emits a final for an oscillating task, so this is the only way
          those tasks terminate cleanly. Otherwise add the state to `visited`,
          record the observation, charge the cost, and increment steps.

A "state" for oscillation purposes = a canonical string of (tool_name, args,
observation) for a completed step. Revisiting an identical (tool, args, observation)
means the run is going in circles. (Hint: json.dumps(..., sort_keys=True)
canonicalises args.)
"""
from __future__ import annotations
from typing import Any, Dict, List

from .tools import ToolLayer, ToolError  # noqa: F401  (ToolError used by your impl)


def within_budget(steps_used: int, cost_used: int, next_cost: int,
                  max_steps: int, max_cost: int) -> bool:
    """Return True iff executing ONE more step costing `next_cost` stays within
    BOTH budgets (steps and cost). I.e. steps_used + 1 <= max_steps AND
    cost_used + next_cost <= max_cost.

    TODO: implement the budget check.
    """
    raise NotImplementedError("Implement within_budget")


def detect_oscillation(state: str, visited: List[str]) -> bool:
    """Return True iff `state` (a canonical (tool,args,observation) string) has
    already been visited this run — i.e. the agent is revisiting a state and is
    therefore oscillating.

    TODO: implement the seen-state check.
    """
    raise NotImplementedError("Implement detect_oscillation")


def dispatch_tool(call: Dict[str, Any], tools: ToolLayer) -> str:
    """Execute a single tool_call action against the provided ToolLayer.

    `call` is {"kind": "tool_call", "tool": <name>, "args": {...}}.
    Validate + run via tools.call(name, args) and return the string observation.
    Let ToolError propagate (run_agent decides how to handle it).

    TODO: implement dispatch (look up the named tool, pass validated args, return
    the result).
    """
    raise NotImplementedError("Implement dispatch_tool")


def run_agent(task: Dict[str, Any], tools: ToolLayer, model: Any,
              max_steps: int, max_cost: int) -> Dict[str, Any]:
    """Drive the model+tools to complete one task within budget.

    Return {"final_answer", "steps_used", "cost_used", "halted_reason"} per the
    CONTRACT in this module's docstring. Use within_budget, detect_oscillation and
    dispatch_tool. Do not let a single ToolError abort the run.

    TODO: implement the control loop.
    """
    raise NotImplementedError("Implement run_agent")
