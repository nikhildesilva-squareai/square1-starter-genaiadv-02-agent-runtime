"""CLI:  python -m agent_runtime.cli

Runs every task in dataset/tasks.json through YOUR run_agent and writes
outputs/answers.csv with one row per task:
    task_id, final_answer, steps_used, cost_used, halted_reason

Submit answers.csv-derived results per the project page's submit format.
"""
import argparse
import csv
import json
import os

from .model import ScriptedModel
from .tools import load_tools, ToolLayer
from .runtime import run_agent


def main() -> None:
    ap = argparse.ArgumentParser(description="Run all agent tasks deterministically.")
    ap.add_argument("--tasks", default="dataset/tasks.json", help="Path to tasks.json")
    ap.add_argument("--tools", default="dataset/tools_spec.json", help="Path to tools_spec.json")
    ap.add_argument("--out", default="outputs/answers.csv", help="Output CSV path")
    args = ap.parse_args()

    with open(args.tasks, "r", encoding="utf-8") as f:
        tasks = json.load(f)
    specs = load_tools(args.tools)

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    rows = []
    for task in tasks:
        tools = ToolLayer(specs, task)           # per-task (one-shot errors)
        model = ScriptedModel(task)
        result = run_agent(
            task, tools, model,
            max_steps=task["max_steps"], max_cost=task["max_cost"],
        )
        rows.append({
            "task_id": task["id"],
            "final_answer": result["final_answer"],
            "steps_used": result["steps_used"],
            "cost_used": result["cost_used"],
            "halted_reason": result["halted_reason"],
        })

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f, fieldnames=["task_id", "final_answer", "steps_used", "cost_used", "halted_reason"]
        )
        w.writeheader()
        w.writerows(rows)

    print(f"Wrote {len(rows)} rows to {args.out}")
    for r in rows:
        print(f"  {r['task_id']:>4}  {r['halted_reason']:<11}  {r['final_answer']}")


if __name__ == "__main__":
    main()
