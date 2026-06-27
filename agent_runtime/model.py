"""
PROVIDED — do not edit.

ScriptedModel stands in for a live LLM. Given a task and the history so far, it
returns the NEXT action it "wants" to take. It is a deterministic state machine
driven by each task's `script` (see dataset/data_dictionary.md). This is what
lets us grade your control loop with NO real model calls.

An ACTION is one of:
    {"kind": "tool_call", "tool": <name>, "args": {...}}
    {"kind": "final",      "answer": <str>}

A HISTORY record (your loop appends one per executed step) is:
    {"action": <action dict>, "observation": <str> | {"error": <str>}}

Behaviour of the four script intents:
  * call   -> propose the tool call; advance after your loop records a result.
  * final  -> propose a final answer (literal, or the last observation).
  * loop   -> OSCILLATION: alternate pair[0], pair[1], pair[0], ... forever.
              The model never volunteers a final here — your loop must detect the
              revisited state and halt.
  * retry  -> the tool errors the first time it is called this task (the tool
              layer enforces that); the model re-issues the identical call after
              an error observation, then advances on success.
"""
from __future__ import annotations
from typing import Any, Dict, List


def _is_error(obs: Any) -> bool:
    return isinstance(obs, dict) and "error" in obs


class ScriptedModel:
    def __init__(self, task: Dict[str, Any]):
        self.task = task
        self.script: List[Dict[str, Any]] = task["script"]

    # -- helpers ---------------------------------------------------------------
    @staticmethod
    def _successful_calls(history: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """History records whose action was a tool_call with a non-error result."""
        out = []
        for h in history:
            if h.get("action", {}).get("kind") == "tool_call" and not _is_error(h.get("observation")):
                out.append(h)
        return out

    @staticmethod
    def _last(history):
        return history[-1] if history else None

    # -- the model -------------------------------------------------------------
    def next_action(self, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Return the next action given the steps taken so far."""
        last = self._last(history)

        # If the most recent observation was an error, the model RETRIES the same
        # call (it does not give up). This is the transient-error recovery path.
        if last is not None and _is_error(last.get("observation")):
            a = last["action"]
            return {"kind": "tool_call", "tool": a["tool"], "args": dict(a["args"])}

        # Count successful tool calls so far -> how far through the script we are.
        done = len(self._successful_calls(history))

        # Find which intent we are on by walking the script and consuming one
        # "call"/"retry" intent per successful call already in history.
        idx = 0
        consumed = 0
        for intent in self.script:
            do = intent["do"]
            if do in ("call", "retry"):
                if consumed < done:
                    consumed += 1
                    idx += 1
                    continue
                # This is the next call to make.
                return {"kind": "tool_call", "tool": intent["tool"], "args": dict(intent["args"])}
            elif do == "loop":
                # Oscillation: alternate the pair forever based on calls made.
                pair = intent["pair"]
                nxt = pair[done % 2]
                return {"kind": "tool_call", "tool": nxt["tool"], "args": dict(nxt["args"])}
            elif do == "final":
                if intent.get("from_last"):
                    last_ok = self._successful_calls(history)
                    answer = last_ok[-1]["observation"] if last_ok else ""
                else:
                    answer = intent.get("answer", "")
                return {"kind": "final", "answer": answer}
            idx += 1

        # Script exhausted with no explicit final: emit the last good observation.
        last_ok = self._successful_calls(history)
        return {"kind": "final", "answer": last_ok[-1]["observation"] if last_ok else ""}
