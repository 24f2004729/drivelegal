"""
main.py — DriveLegal entry point
─────────────────────────────────────────────────────────────────────────────
Usage:
    python main.py              # interactive CLI
    python main.py --demo       # run demo queries
    python main.py --web        # launch Gradio web UI (pip install gradio)
    python main.py --query "Fine for drunk driving in Delhi"
─────────────────────────────────────────────────────────────────────────────
"""

import argparse
import sys
import os

# Allow running from the project root
sys.path.insert(0, os.path.dirname(__file__))

from drivelegal.ui.cli import run_interactive, run_demo
from drivelegal.modules.intent import handle
from drivelegal.ui.renderer import render


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="drivelegal",
        description="DriveLegal — AI Traffic Law & Challan Calculator",
    )
    parser.add_argument("--demo",  action="store_true", help="Run demo queries")
    parser.add_argument("--web",   action="store_true", help="Launch Gradio web UI")
    parser.add_argument("--query", "-q", type=str,      help="Single query (non-interactive)")
    args = parser.parse_args()

    if args.demo:
        run_demo()
    elif args.web:
        from drivelegal.ui.gradio_ui import launch
        launch()
    elif args.query:
        response = handle(args.query)
        print(render(response))
    else:
        run_interactive()


if __name__ == "__main__":
    main()
