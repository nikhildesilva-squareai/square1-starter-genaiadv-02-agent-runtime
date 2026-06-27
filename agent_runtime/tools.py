"""
PROVIDED — do not edit.

The mock tool layer. Pure, deterministic implementations of the four tools in
dataset/tools_spec.json, plus:
  * per-call cost,
  * the ONE-SHOT transient error used by `retry` tasks (the named tool fails the
    first time it is invoked for that task, then succeeds),
  * minimal JSON-schema arg validation helpers your dispatch_tool should use.

Your control loop talks to this layer through dispatch_tool() (which YOU write).
"""
from __future__ import annotations
import json
import os
from typing import Any, Dict, List


class ToolError(Exception):
    """Raised by the tool layer for a (possibly transient) tool failure."""


# -- reference implementations of the four tools -----------------------------
def _arith(expression: str) -> str:
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        raise ToolError("calculator: illegal characters in expression")
    try:
        val = eval(expression, {"__builtins__": {}}, {})  # safe: charset-restricted
    except Exception as e:  # noqa: BLE001
        raise ToolError(f"calculator: {e}")
    if isinstance(val, float) and val.is_integer():
        val = int(val)
    return str(val)


def _kv(kv: Dict[str, str], key: str) -> str:
    return kv.get(key, "NOT_FOUND")


def _strop(op: str, text: str) -> str:
    if op == "upper":
        return text.upper()
    if op == "lower":
        return text.lower()
    if op == "reverse":
        return text[::-1]
    if op == "length":
        return str(len(text))
    raise ToolError(f"string_op: bad op {op!r}")


def _concat(a: str, b: str, sep: str = " ") -> str:
    return f"{a}{sep}{b}"


def validate_args(args: Dict[str, Any], schema: Dict[str, Any]) -> None:
    """Tiny JSON-Schema check: required keys present, no unexpected keys, enums."""
    props = schema.get("properties", {})
    for req in schema.get("required", []):
        if req not in args:
            raise ToolError(f"missing required arg {req!r}")
    if schema.get("additionalProperties") is False:
        for k in args:
            if k not in props:
                raise ToolError(f"unexpected arg {k!r}")
    for k, v in args.items():
        spec = props.get(k, {})
        if "enum" in spec and v not in spec["enum"]:
            raise ToolError(f"arg {k!r}={v!r} not in {spec['enum']}")


class ToolLayer:
    """Holds the tool specs and applies the one-shot transient error for a task."""

    def __init__(self, specs: List[Dict[str, Any]], task: Dict[str, Any] | None = None):
        self.specs = {s["name"]: s for s in specs}
        # Which (tool,args) pairs should fail exactly once (from `retry` intents).
        self._pending_errors = set()
        if task:
            for intent in task.get("script", []):
                if intent.get("do") == "retry":
                    self._pending_errors.add(self._key(intent["tool"], intent["args"]))

    @staticmethod
    def _key(tool: str, args: Dict[str, Any]) -> str:
        return tool + "|" + json.dumps(args, sort_keys=True)

    def spec(self, name: str) -> Dict[str, Any]:
        if name not in self.specs:
            raise ToolError(f"unknown tool {name!r}")
        return self.specs[name]

    def cost(self, name: str) -> int:
        return int(self.spec(name).get("cost", 1))

    def call(self, name: str, args: Dict[str, Any]) -> str:
        """Validate, maybe fail once (transient), else run the tool. Returns a str."""
        spec = self.spec(name)
        validate_args(args, spec["schema"])

        k = self._key(name, args)
        if k in self._pending_errors:
            self._pending_errors.discard(k)  # fail once, succeed thereafter
            raise ToolError(f"{name}: transient upstream error (retry)")

        fn = spec["fn"]
        if fn == "arith":
            return _arith(args["expression"])
        if fn == "kv":
            return _kv(spec.get("kv", {}), args["key"])
        if fn == "strop":
            return _strop(args["op"], args["text"])
        if fn == "concat":
            return _concat(args["a"], args["b"], args.get("sep", " "))
        raise ToolError(f"tool {name!r} has unknown fn {fn!r}")


def load_tools(path: str = "dataset/tools_spec.json") -> List[Dict[str, Any]]:
    """Load the tool specs JSON (list of tool definitions)."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"tools spec not found at {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
