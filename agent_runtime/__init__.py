"""Reliable Agent Runtime — Square 1 AI starter.

You implement the control loop (run_agent, dispatch_tool, detect_oscillation,
within_budget). The ScriptedModel and the tool layer are PROVIDED — do not edit
them; they stand in for a real LLM + real tools so grading is deterministic.
"""
from .model import ScriptedModel
from .tools import load_tools, ToolLayer, ToolError
from .runtime import run_agent, dispatch_tool, detect_oscillation, within_budget

__all__ = [
    "ScriptedModel",
    "load_tools",
    "ToolLayer",
    "ToolError",
    "run_agent",
    "dispatch_tool",
    "detect_oscillation",
    "within_budget",
]
