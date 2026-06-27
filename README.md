# Square 1 AI — Starter: Reliable Agent Runtime

> Starter kit for a **Square 1 AI · Advanced Generative AI** project. Function stubs + contract tests (they FAIL until you implement them) + the provided dataset. The dataset is 100% synthetic and Square 1-owned. MIT licensed.

---

# Reliable Agent Runtime — starter

Starter for Square 1 AI **Advanced Generative AI · Project 2**. Build the agent
**control loop** that drives a *provided* scripted model over *provided* mock
tools — reliably, within budget, without looping forever. No live LLM, fully
deterministic.

## Setup
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Get the data
Download the dataset from your project page (Resources → Dataset) into `dataset/`
so you have `dataset/tasks.json` and `dataset/tools_spec.json`.

## What's provided vs what you build
- **Provided (do not edit):** `agent_runtime/model.py` (`ScriptedModel`, the
  stand-in LLM) and `agent_runtime/tools.py` (the mock `ToolLayer` + one-shot
  transient errors). These make grading LLM-free.
- **You implement:** `agent_runtime/runtime.py` — `within_budget`,
  `detect_oscillation`, `dispatch_tool`, and `run_agent` (the loop).

## Your task
Three tests define the contract — they fail until you implement the stubs:
```bash
pytest -q
python -m agent_runtime.cli            # runs all tasks -> outputs/answers.csv
```
The loop must: (1) **never exceed** `max_steps`/`max_cost` — halt with
`final_answer="BUDGET_EXCEEDED"`, `halted_reason="budget"`; (2) **detect
oscillation** — when a (tool, args, observation) state repeats, halt with
`halted_reason="oscillation"` and return the **first** observation of the run as
the recovery answer; (3) **dispatch** the named tool with schema-validated args
and feed the result back; (4) **survive a one-off tool error** — record it and let
the model retry instead of aborting.

`outputs/answers.csv` has one row per task: `task_id, final_answer, steps_used,
cost_used, halted_reason`. Submit per the project page's submit format.

Full brief, rubric, and references are on your Square 1 project page. MIT licensed.
