"""
ui/renderer.py
─────────────────────────────────────────────────────────────────────────────
Response renderer — converts structured dicts from intent.handle() into
human-readable, emoji-rich terminal output.

Kept as a pure formatting layer: no business logic here.
─────────────────────────────────────────────────────────────────────────────
"""

from __future__ import annotations
from ..modules.challan import ChallanResult


_DIV  = "─" * 52
_DIV2 = "═" * 52


def render(response: dict) -> str:
    """Render a response dict to a formatted string."""
    if response.get("error"):
        return _render_error(response)

    intent = response.get("intent", "help")
    data   = response.get("data", {})
    loc    = response.get("location", "")

    dispatch = {
        "challan":   _render_challan,
        "speed":     _render_speed,
        "documents": _render_documents,
        "portal":    _render_portal,
        "emergency": _render_emergency,
        "list_all":  _render_list_all,
        "overview":  _render_overview,
        "supported": _render_supported,
        "help":      _render_help,
    }

    fn = dispatch.get(intent, _render_help)
    return fn(data, loc)


# ─── Individual renderers ─────────────────────────────────────────────────────

def _render_challan(data: dict, loc: str) -> str:
    r: ChallanResult = data["result"]
    lines = [
        f"💰  CHALLAN CALCULATOR",
        f"    Location   : {loc}",
        _DIV,
        f"    Violation  : {r.violation}",
        f"    Vehicle    : {r.vehicle.replace('_', ' ').title()}",
        f"    Fine       : {r.summary()}",
    ]
    if r.extra_fields.get("fine_per_extra_passenger"):
        lines.append(f"    Extra pass : {r.currency} {r.extra_fields['fine_per_extra_passenger']:,} per extra passenger")
    if r.extra_fields.get("fine_per_extra_tonne"):
        lines.append(f"    Extra load : {r.currency} {r.extra_fields['fine_per_extra_tonne']:,} per extra tonne")
    if r.section:
        lines.append(f"    Section    : {r.section}")
    if r.note:
        lines.append(f"    Details    : {r.note}")
    if r.extra_fields.get("imprisonment"):
        lines.append(f"    Imprisonment: {r.extra_fields['imprisonment']}")
    if r.extra_fields.get("licence_action"):
        lines.append(f"    Licence    : {r.extra_fields['licence_action']}")
    lines.append(_DIV)
    lines.append(f"    Source     : {r.source}")
    if r.pay_portal:
        lines.append(f"    Pay online : {r.pay_portal}")
    return "\n".join(lines)


def _render_speed(data: dict, loc: str) -> str:
    r = data["result"]
    lines = [
        f"🚗  SPEED LIMIT",
        f"    Location   : {loc}",
        _DIV,
        f"    Road type  : {r.road_type.replace('_', ' ').title()}",
        f"    Vehicle    : {r.vehicle.replace('_', ' ').title()}",
        f"    Limit      : {r.display()}",
    ]
    if r.note:
        lines.append(f"    Note       : {r.note}")
    return "\n".join(lines)


def _render_documents(data: dict, loc: str) -> str:
    docs = data["documents"]
    lines = [f"📄  REQUIRED DOCUMENTS — {loc}", _DIV]
    for i, d in enumerate(docs, 1):
        lines.append(f"    {i}. {d}")
    return "\n".join(lines)


def _render_portal(data: dict, loc: str) -> str:
    portals = data["portals"]
    lines = [f"🌐  E-CHALLAN / PAYMENT PORTALS — {loc}", _DIV]
    for label, url in portals.items():
        lines.append(f"    {label:<30} {url}")
    return "\n".join(lines)


def _render_emergency(data: dict, loc: str) -> str:
    contacts = data["contacts"]
    lines = [f"🆘  EMERGENCY CONTACTS — {loc}", _DIV]
    for service, number in contacts.items():
        svc = service.replace("_", " ").title()
        lines.append(f"    {svc:<35} {number}")
    return "\n".join(lines)


def _render_list_all(data: dict, loc: str) -> str:
    rows    = data["violations"]
    loc_obj = data.get("location_obj")
    currency = rows[0]["currency"] if rows else ""

    lines = [f"📋  ALL VIOLATIONS & FINES — {loc}", f"    Currency: {currency}", _DIV]
    lines.append(f"    {'Violation':<40} {'Fine (first)':<18} {'Repeat'}")
    lines.append(f"    {'─'*40} {'─'*18} {'─'*12}")

    for row in rows:
        fine  = f"{currency} {row['fine_first']:,}" if row.get("fine_first") else "Court / varies"
        rpt   = f"{currency} {row['fine_repeat']:,}" if row.get("fine_repeat") else "—"
        tag   = " ★" if row.get("state_override") else ""
        lines.append(f"    {(row['name'] + tag):<40} {fine:<18} {rpt}")

    lines.append(_DIV)
    lines.append("    ★ = State/region-level override")
    return "\n".join(lines)


def _render_overview(data: dict, loc: str) -> str:
    ov = data["overview"]
    lines = [f"📚  TRAFFIC LAW OVERVIEW — {loc}", _DIV]

    # Speed limits summary
    if ov.get("speed_limits"):
        lines.append(f"\n  🚗 SPEED LIMITS ({ov['speed_unit']})")
        for road, vmap in list(ov["speed_limits"].items())[:4]:
            car_lim = vmap.get("car") or vmap.get("note", "no limit")
            lines.append(f"    {road.replace('_',' ').title():<25}  Car: {car_lim}")

    # Top violations
    if ov.get("violations"):
        lines.append(f"\n  ⚠️  KEY VIOLATIONS (top 8)  |  Currency: {ov['currency']}")
        for key, vdata in list(ov["violations"].items())[:8]:
            fine = vdata.get("fine_first", 0) or 0
            lines.append(f"    {key.replace('_',' ').title():<40} {ov['currency']} {fine:>8,}")

    # Documents
    if ov.get("documents"):
        lines.append(f"\n  📄 REQUIRED DOCUMENTS")
        for doc in ov["documents"]:
            lines.append(f"    • {doc}")

    # Emergency
    if ov.get("emergency"):
        lines.append(f"\n  🆘 EMERGENCY NUMBERS")
        for svc, num in list(ov["emergency"].items())[:4]:
            lines.append(f"    {svc.replace('_',' ').title():<30} {num}")

    return "\n".join(lines)


def _render_supported(data: dict, loc: str) -> str:
    entries = data["supported"]
    lines   = [f"🌍  SUPPORTED COUNTRIES & REGIONS", _DIV]
    for e in entries:
        lines.append(f"\n    🏳️  {e['name']} ({e['code']})")
        for r in e.get("regions", []):
            lines.append(f"         └─ {r}")
    return "\n".join(lines)


def _render_help(data: dict, loc: str) -> str:
    return data.get("guide", "Type 'help' for usage examples.")


def _render_error(response: dict) -> str:
    msg  = response.get("error", "Unknown error")
    sugg = response.get("data", {}).get("suggestions", [])
    lines = [f"❌  {msg}"]
    if sugg:
        lines.append(f"    Did you mean: {', '.join(sugg[:4])}?")
    return "\n".join(lines)
