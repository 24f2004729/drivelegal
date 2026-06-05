"""
modules/intent.py
─────────────────────────────────────────────────────────────────────────────
Intent router — classifies a natural-language query and dispatches it to the
correct module, returning a structured response dict ready for any UI.

Intent categories:
  challan      → challan.py  (fine calculation)
  speed_limit  → laws.py     (speed limit lookup)
  documents    → laws.py     (required documents)
  portal       → laws.py     (e-challan portal)
  emergency    → emergency.py
  overview     → laws.py     (full law overview for a location)
  supported    → static      (list supported countries/regions)
  help         → static      (usage guide)
─────────────────────────────────────────────────────────────────────────────
"""

from __future__ import annotations
from enum import Enum, auto

from .geo import resolve_location
from .challan import (
    detect_violation, detect_vehicle, is_speed_query,
    calculate_challan, list_all_violations, ChallanResult, ChallanError,
)
from .laws import detect_road_type, get_speed_limit, get_required_documents, get_echallan_portal, get_country_overview
from .emergency import get_emergency_contacts
from ..data.india import STATES as INDIA_STATES
from ..data.global_db import COUNTRIES


# ─── Intent enum ─────────────────────────────────────────────────────────────

class Intent(Enum):
    CHALLAN     = auto()
    SPEED       = auto()
    DOCUMENTS   = auto()
    PORTAL      = auto()
    EMERGENCY   = auto()
    OVERVIEW    = auto()
    LIST_ALL    = auto()
    SUPPORTED   = auto()
    HELP        = auto()
    UNKNOWN     = auto()


# ─── Intent detection keywords ────────────────────────────────────────────────

_INTENT_PATTERNS: list[tuple[list[str], Intent]] = [
    (["challan", "fine", "penalty", "penalt", "fee", "charge", "how much",
      "what.*cost", "compoundin"],                                          Intent.CHALLAN),
    (["speed limit", "speed", "how fast", "max speed", "maximum speed",
      "speed on", "limit on"],                                              Intent.SPEED),
    (["document", "papers", "carry", "mandatory", "required", "what.*need",
      "what.*bring", "need.*drive"],                                        Intent.DOCUMENTS),
    (["pay", "portal", "online", "e-challan", "echallan", "website",
      "payment", "pay.*challan"],                                           Intent.PORTAL),
    (["emergency", "ambulance", "police number", "fire.*number",
      "helpline", "contact", "accident number", "sos", "call.*help"],      Intent.EMERGENCY),
    (["all.*violation", "list.*violation", "all.*fine", "list.*fine",
      "all.*offence", "all.*offense", "show.*all"],                        Intent.LIST_ALL),
    (["law", "rule", "regulation", "overview", "traffic.*rule",
      "what.*rule", "about.*traffic"],                                      Intent.OVERVIEW),
    (["support", "which.*country", "countries", "available", "cover",
      "what.*country"],                                                     Intent.SUPPORTED),
    (["help", "how to use", "usage", "example", "what can you", "guide"],  Intent.HELP),
]


def classify(text: str) -> Intent:
    """Classify query into an Intent enum value."""
    import re
    lower = text.lower()
    for triggers, intent in _INTENT_PATTERNS:
        for t in triggers:
            if re.search(t, lower):
                return intent
    # If there's a violation keyword → treat as CHALLAN
    if detect_violation(text):
        return Intent.CHALLAN
    # Speed-related words → SPEED
    if is_speed_query(text):
        return Intent.SPEED
    return Intent.HELP


# ─── Main dispatcher ──────────────────────────────────────────────────────────

def handle(text: str) -> dict:
    """
    Parse query text and return a response dict:
      {
        "intent":    str,
        "location":  str,
        "data":      ... (intent-specific payload),
        "error":     str | None,
      }
    """
    location = resolve_location(text)
    intent   = classify(text)

    base = {"intent": intent.name.lower(), "location": str(location), "error": None}

    # ── CHALLAN ────────────────────────────────────────────────────────────────
    if intent == Intent.CHALLAN:
        violation_key = detect_violation(text)
        if not violation_key:
            # No specific violation → list all
            rows = list_all_violations(location)
            return {**base, "intent": "list_all", "data": {"violations": rows, "location_obj": location}}

        vehicle = detect_vehicle(text)
        result  = calculate_challan(location, violation_key, vehicle)

        if isinstance(result, ChallanError):
            return {**base, "error": result.message,
                    "data": {"suggestions": result.suggestions}}

        return {**base, "data": {"result": result}}

    # ── SPEED ──────────────────────────────────────────────────────────────────
    if intent == Intent.SPEED:
        road_type   = detect_road_type(text)
        vehicle     = detect_vehicle(text)
        from .challan import detect_vehicle as dv
        result = get_speed_limit(location, road_type, vehicle)

        if isinstance(result, dict) and "error" in result:
            return {**base, "error": result["error"],
                    "data": {"available_road_types": result.get("available_road_types", [])}}

        return {**base, "data": {"result": result}}

    # ── DOCUMENTS ──────────────────────────────────────────────────────────────
    if intent == Intent.DOCUMENTS:
        docs = get_required_documents(location)
        return {**base, "data": {"documents": docs}}

    # ── PORTAL ────────────────────────────────────────────────────────────────
    if intent == Intent.PORTAL:
        portals = get_echallan_portal(location)
        return {**base, "data": {"portals": portals}}

    # ── EMERGENCY ─────────────────────────────────────────────────────────────
    if intent == Intent.EMERGENCY:
        contacts = get_emergency_contacts(location)
        return {**base, "data": {"contacts": contacts}}

    # ── LIST ALL ──────────────────────────────────────────────────────────────
    if intent == Intent.LIST_ALL:
        rows = list_all_violations(location)
        return {**base, "data": {"violations": rows, "location_obj": location}}

    # ── OVERVIEW ──────────────────────────────────────────────────────────────
    if intent == Intent.OVERVIEW:
        overview = get_country_overview(location)
        return {**base, "data": {"overview": overview}}

    # ── SUPPORTED ─────────────────────────────────────────────────────────────
    if intent == Intent.SUPPORTED:
        return {**base, "data": {"supported": _supported_list()}}

    # ── HELP / FALLBACK ───────────────────────────────────────────────────────
    return {**base, "intent": "help", "data": {"guide": _help_text()}}


# ─── Static payloads ─────────────────────────────────────────────────────────

def _supported_list() -> list[dict]:
    entries = [
        {
            "code":    "IN",
            "name":    "India",
            "regions": [f"{v['name']} ({k})" for k, v in INDIA_STATES.items()],
        }
    ]
    for code, data in COUNTRIES.items():
        entry = {"code": code, "name": data["name"], "regions": []}
        for rc, rd in data.get("regions", {}).items():
            entry["regions"].append(f"{rd['name']} ({rc})")
        entries.append(entry)
    return entries


def _help_text() -> str:
    return (
        "DriveLegal — AI Traffic Law & Challan Calculator\n"
        "─" * 50 + "\n"
        "Try queries like:\n"
        "  💰  'Fine for drunk driving in Delhi'\n"
        "  💰  'Challan for no helmet in Karnataka for bike'\n"
        "  🚗  'Speed limit on national highway for car in India'\n"
        "  📋  'List all violations in Singapore'\n"
        "  📄  'What documents do I need to carry in Germany?'\n"
        "  🆘  'Emergency numbers in California'\n"
        "  🌐  'How to pay challan online in Maharashtra'\n"
        "  📚  'Traffic rules overview for UAE'\n"
        "  🌍  'Which countries are supported?'\n"
    )
