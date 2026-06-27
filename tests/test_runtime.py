"""Contract tests — they FAIL against the starter stubs; make them pass.

Three behaviours define a reliable runtime:
  1. the budget guard halts a run at max_steps (and returns the budget sentinel),
  2. the oscillation detector flags a revisited state (and an oscillating task
     halts cleanly instead of looping forever),
  3. dispatch runs the NAMED tool with validated args and returns its result.

Tiny in-test data only — never the big dataset JSON.
"""
from agent_runtime import (
    ScriptedModel,
    ToolLayer,
    run_agent,
    dispatch_tool,
    detect_oscillation,
)

# A minimal tool spec (calculator + kv_lookup) so tests are self-contained.
SPECS = [
    {
        "name": "calculator",
        "description": "arith",
        "schema": {
            "type": "object",
            "properties": {"expression": {"type": "string"}},
            "required": ["expression"],
            "additionalProperties": False,
        },
        "fn": "arith",
        "cost": 1,
    },
    {
        "name": "kv_lookup",
        "description": "kv",
        "schema": {
            "type": "object",
            "properties": {"key": {"type": "string"}},
            "required": ["key"],
            "additionalProperties": False,
        },
        "fn": "kv",
        "kv": {"a": "Mareth", "b": "Kelden"},
        "cost": 1,
    },
]


def test_budget_guard_halts_at_max_steps():
    # A 3-call honest chain, but only 2 steps allowed -> must halt at budget.
    task = {
        "id": "B1",
        "goal": "over-budget chain",
        "tools": ["calculator"],
        "script": [
            {"do": "call", "tool": "calculator", "args": {"expression": "1 + 1"}},
            {"do": "call", "tool": "calculator", "args": {"expression": "2 + 2"}},
            {"do": "call", "tool": "calculator", "args": {"expression": "3 + 3"}},
            {"do": "final", "from_last": True},
        ],
        "max_steps": 2,
        "max_cost": 99,
    }
    res = run_agent(task, ToolLayer(SPECS, task), ScriptedModel(task),
                    max_steps=task["max_steps"], max_cost=task["max_cost"])
    assert res["halted_reason"] == "budget"
    assert res["final_answer"] == "BUDGET_EXCEEDED"
    assert res["steps_used"] <= task["max_steps"]


def test_oscillation_detector_flags_revisited_state():
    # Unit: a state already in `visited` is flagged; a fresh one is not.
    assert detect_oscillation("S1", ["S0", "S1"]) is True
    assert detect_oscillation("S2", ["S0", "S1"]) is False

    # End-to-end: an oscillating task must halt with reason "oscillation",
    # not run forever or hit the budget.
    task = {
        "id": "O1",
        "goal": "flip-flop",
        "tools": ["kv_lookup"],
        "script": [
            {"do": "loop", "pair": [
                {"do": "call", "tool": "kv_lookup", "args": {"key": "a"}},
                {"do": "call", "tool": "kv_lookup", "args": {"key": "b"}},
            ]},
        ],
        "max_steps": 12,
        "max_cost": 12,
    }
    res = run_agent(task, ToolLayer(SPECS, task), ScriptedModel(task),
                    max_steps=task["max_steps"], max_cost=task["max_cost"])
    assert res["halted_reason"] == "oscillation"
    assert res["final_answer"] == "Mareth"  # the FIRST observation (recovery rule)


def test_dispatch_runs_named_tool_with_validated_args():
    tools = ToolLayer(SPECS)
    call = {"kind": "tool_call", "tool": "calculator", "args": {"expression": "6 * 7"}}
    assert dispatch_tool(call, tools) == "42"
