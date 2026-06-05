"""
ui/cli.py
─────────────────────────────────────────────────────────────────────────────
Interactive command-line interface for DriveLegal.

Run:
    python main.py                  # interactive REPL
    python main.py --demo           # pre-built demo queries
─────────────────────────────────────────────────────────────────────────────
"""

from __future__ import annotations
import sys

from ..modules.intent import handle
from .renderer import render


BANNER = """
╔══════════════════════════════════════════════════════╗
║          🚦  D R I V E L E G A L  🚦                ║
║    AI Traffic Law & Challan Calculator               ║
║    Road Safety Hackathon 2026 — IIT Madras (CoERS)  ║
║    Type 'help' for examples  |  'exit' to quit       ║
╚══════════════════════════════════════════════════════╝
"""

DEMO_QUERIES = [
    "Traffic laws overview for India",
    "Fine for drunk driving in Delhi",
    "Challan for no helmet in Bengaluru for bike",
    "Speed limit on national highway for car in Maharashtra",
    "Fine for speeding in California",
    "What documents do I need in Germany?",
    "Emergency numbers in Singapore",
    "How to pay challan online in Tamil Nadu?",
    "All violations in UAE",
    "Speed limit on autobahn Germany",
    "Fine for red light jumping in New York",
    "Which countries are supported?",
]


def run_interactive() -> None:
    """Start interactive REPL."""
    print(BANNER)
    while True:
        try:
            text = input("  > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  Stay safe on the road! 🚦")
            sys.exit(0)

        if not text:
            continue
        if text.lower() in ("exit", "quit", "q", "bye"):
            print("  Stay safe on the road! 🚦")
            break

        response = handle(text)
        print()
        print(render(response))
        print()


def run_demo() -> None:
    """Run a set of pre-built queries for demonstration."""
    print(BANNER)
    print("═" * 54)
    print("  DEMO MODE — running sample queries")
    print("═" * 54)
    for q in DEMO_QUERIES:
        print(f"\n  🟡  Query: {q}")
        print()
        response = handle(q)
        print(render(response))
        print("\n" + "─" * 54)
