"""
drivelegal/ui
─────────────
User-interface layer.

  renderer   — converts response dicts → formatted strings (UI-agnostic)
  cli        — interactive terminal REPL + demo mode
  gradio_ui  — optional Gradio web interface (requires: pip install gradio)
"""
from .renderer import render
from .cli import run_interactive, run_demo

__all__ = ["render", "run_interactive", "run_demo"]
