"""
DriveLegal — AI-Powered Traffic Law & Challan Calculator
─────────────────────────────────────────────────────────
Road Safety Hackathon 2026 | IIT Madras (CoERS, RBG Labs)
Theme: AI in Road Safety

Package layout
──────────────
  drivelegal/
  ├── data/
  │   ├── india.py       ← MV Act 2019 + 9 state overrides
  │   └── global_db.py   ← USA (4 states), UK, Germany, Singapore, Australia, UAE
  ├── modules/
  │   ├── geo.py         ← offline geo-fence / location resolver
  │   ├── challan.py     ← challan calculator (violation × vehicle × location)
  │   ├── laws.py        ← speed limits, documents, portals
  │   ├── emergency.py   ← emergency contact lookup
  │   └── intent.py      ← NL query classifier + dispatcher
  ├── ui/
  │   ├── renderer.py    ← response → formatted string
  │   ├── cli.py         ← interactive REPL + demo
  │   └── gradio_ui.py   ← optional web UI
  └── main.py            ← entry point (top-level)
"""
__version__ = "1.0.0"
__author__  = "DriveLegal Team"
