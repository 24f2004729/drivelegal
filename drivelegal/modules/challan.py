"""
modules/challan.py
─────────────────────────────────────────────────────────────────────────────
Challan (fine) calculator engine.

Given a location, violation key, and vehicle type, returns the applicable
fine, supporting note, legal section, and data source.

Resolution priority:
  1. State/region-level override  (geo-fenced local compounding fee)
  2. National baseline fine
  3. Not found → helpful error
─────────────────────────────────────────────────────────────────────────────
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional

from ..modules.geo import Location
from ..data.india import NATIONAL_VIOLATIONS, STATES as INDIA_STATES, ECHALLAN_PORTALS
from ..data.global_db import COUNTRIES


# ─── Violation keyword → DB key mapping ──────────────────────────────────────

_VIOLATION_KEYWORDS: list[tuple[list[str], str]] = [
    # (trigger words,  db_key)
    (["drunk", "drink", "alcohol", "dui", "dwi", "bac", "breathaly", "inebriat"], "drunk_driving"),
    (["red light", "signal jump", "traffic light", "jump.*signal", "signal.*jump"], "red_light_jumping"),
    (["helmet"],                                                                    "no_helmet"),
    (["seatbelt", "seat belt", "seat-belt", "belt"],                               "no_seatbelt"),
    (["mobile", "phone", "texting", "text.*driv", "handheld"],                     "mobile_phone_driving"),
    (["triple", "three.*ride", "3.*rider"],                                        "triple_riding"),
    (["juvenile", "minor", "underage", "child.*driv"],                             "juvenile_driving"),
    (["ambulance", "emergency vehicle", "give way"],                               "not_giving_way_to_ambulance"),
    (["overload.*good", "excess.*weight", "overweight.*vehicl", "goods.*overload"],"overloading_goods"),
    (["overload.*passenger", "extra.*passenger", "passenger.*overload"],           "overloading_passengers"),
    (["pollution", "puc", "emission cert", "pucc"],                               "no_pollution_certificate"),
    (["racing", "street race", "drag race"],                                       "racing_on_road"),
    (["licence", "license", "without.*licen", "no.*licen"],                        "without_valid_licence"),
    (["insurance", "uninsured", "no.*insur"],                                      "no_insurance"),
    (["wrong side", "wrong.*lane", "wrong.*direction"],                            "wrong_side_driving"),
    (["dangerous", "reckless", "hazardous"],                                       "dangerous_driving"),
    (["rc ", " rc", "registration cert", "no.*rc", "without.*rc"],                 "no_rc"),
    (["parking", "no park", "illegal park"],                                       "no_parking"),
    (["horn", "silent zone", "school zone.*horn"],                                 "using_horn_in_silent_zone"),
    (["reflective", "jacket", "night.*jacket"],                                    "not_wearing_reflective_jacket"),
    (["lane", "lane.*violat", "wrong.*lane"],                                      "lane_violation"),
    (["odd even", "odd-even"],                                                     "odd_even_violation"),
    (["tailgat", "follow.*close"],                                                 "tailgating"),
    # US-specific
    (["hit and run", "flee.*scene"],                                               "hit_and_run"),
    # UK-specific
    (["mot ", "mot cert", "roadworthy"],                                           "no_mot"),
    # Singapore racing
    (["illegal.*racing", "racing.*illegal"],                                       "illegal_racing"),
    # Germany speed bands (partial — main routing via 'speed')
]

_SPEED_VIOLATION_KEYWORDS: list[str] = [
    "speed", "speeding", "fast", "overspeed", "over speed", "over the limit",
    "velocity", "mph over", "kmh over", "km/h over",
]

VEHICLE_ALIASES: dict[str, str] = {
    "car":           "car",
    "bike":          "bike",
    "motorcycle":    "bike",
    "motorbike":     "bike",
    "scooter":       "bike",
    "moped":         "bike",
    "two-wheeler":   "bike",
    "two wheeler":   "bike",
    "2-wheeler":     "bike",
    "truck":         "heavy_vehicle",
    "lorry":         "heavy_vehicle",
    "bus":           "heavy_vehicle",
    "heavy vehicle": "heavy_vehicle",
    "heavy_vehicle": "heavy_vehicle",
    "hmv":           "heavy_vehicle",
    "hgv":           "heavy_vehicle",
    "auto":          "three_wheeler",
    "auto-rickshaw": "three_wheeler",
    "auto rickshaw": "three_wheeler",
    "three wheeler": "three_wheeler",
    "three-wheeler": "three_wheeler",
    "lmv":           "car",
}


# ─── Result objects ───────────────────────────────────────────────────────────

@dataclass
class ChallanResult:
    location:    Location
    violation:   str          # human-readable violation name
    vehicle:     str          # "car", "bike", etc.
    fine_first:  Optional[int]
    fine_repeat: Optional[int]
    currency:    str
    note:        str
    section:     str
    source:      str          # "state override" | "national law" | "regional law"
    pay_portal:  str          # e-challan URL
    extra_fields: dict = field(default_factory=dict)   # imprisonment, licence_action, etc.

    def summary(self) -> str:
        """One-line summary for display."""
        if self.fine_first:
            s = f"{self.currency} {self.fine_first:,}"
            if self.fine_repeat:
                s += f"  (repeat: {self.currency} {self.fine_repeat:,})"
        else:
            s = "Criminal offence — no fixed fine (court decides)"
        return s


@dataclass
class ChallanError:
    message: str
    suggestions: list[str] = field(default_factory=list)


# ─── Public API ───────────────────────────────────────────────────────────────

def detect_violation(text: str) -> Optional[str]:
    """Return db violation key from free text, or None."""
    import re
    lower = text.lower()
    for triggers, key in _VIOLATION_KEYWORDS:
        for t in triggers:
            if re.search(t, lower):
                return key
    return None


def detect_vehicle(text: str) -> str:
    """Return normalised vehicle type string, default 'car'."""
    lower = text.lower()
    for alias, vtype in VEHICLE_ALIASES.items():
        if alias in lower:
            return vtype
    return "car"


def is_speed_query(text: str) -> bool:
    lower = text.lower()
    return any(kw in lower for kw in _SPEED_VIOLATION_KEYWORDS)


def calculate_challan(
    location: Location,
    violation_key: str,
    vehicle_type: str = "car",
) -> ChallanResult | ChallanError:
    """
    Compute fine for a given location + violation + vehicle.

    Two-tier lookup:
      1. Geo-fenced local override (state / region)
      2. National / country baseline
    """
    if location.country_code == "IN":
        return _challan_india(location, violation_key, vehicle_type)
    else:
        return _challan_global(location, violation_key, vehicle_type)


def list_all_violations(location: Location) -> list[dict]:
    """
    Return all violations applicable to this location.

    Merges national + state overrides so state overrides take precedence.
    """
    rows = []
    if location.country_code == "IN":
        national = dict(NATIONAL_VIOLATIONS)
        state_overrides = {}
        if location.region_code and location.region_code in INDIA_STATES:
            state_overrides = INDIA_STATES[location.region_code].get("violations", {})

        merged = {**national, **state_overrides}
        for key, data in merged.items():
            fine = data.get("fine_first", data.get("fine_first", None))
            rows.append({
                "key":         key,
                "name":        _prettify(key),
                "fine_first":  fine,
                "fine_repeat": data.get("fine_repeat"),
                "currency":    "INR",
                "note":        data.get("note", ""),
                "section":     data.get("section", "MV Act 2019"),
                "state_override": key in state_overrides,
            })
    else:
        country_data = COUNTRIES.get(location.country_code, {})
        national = country_data.get("violations", {})
        region_overrides = {}
        if location.region_code:
            region_data = country_data.get("regions", {}).get(location.region_code, {})
            region_overrides = region_data.get("violations", {})

        merged = {**national, **region_overrides}
        currency = country_data.get("currency", "")
        for key, data in merged.items():
            rows.append({
                "key":         key,
                "name":        _prettify(key),
                "fine_first":  data.get("fine_first"),
                "fine_repeat": data.get("fine_repeat"),
                "currency":    currency,
                "note":        data.get("note", ""),
                "section":     data.get("section", ""),
                "state_override": key in region_overrides,
            })
    return rows


# ─── Private helpers ──────────────────────────────────────────────────────────

def _challan_india(
    location: Location,
    violation_key: str,
    vehicle_type: str,
) -> ChallanResult | ChallanError:
    """India-specific challan resolution."""
    state_data  = INDIA_STATES.get(location.region_code or "", {})
    state_violations = state_data.get("violations", {})

    # Geo-fenced state override?
    if violation_key in state_violations:
        v = state_violations[violation_key]
        source = f"{state_data['name']} state-level enforcement"
        portal = state_data.get("portal", ECHALLAN_PORTALS["national"])
    elif violation_key in NATIONAL_VIOLATIONS:
        v      = NATIONAL_VIOLATIONS[violation_key]
        source = "Motor Vehicles (Amendment) Act 2019 — national baseline"
        portal = ECHALLAN_PORTALS["national"]
    else:
        all_keys = list(NATIONAL_VIOLATIONS.keys())
        return ChallanError(
            message=f"Violation '{_prettify(violation_key)}' not found in India database.",
            suggestions=_suggest_violations(violation_key, all_keys),
        )

    return ChallanResult(
        location=location,
        violation=_prettify(violation_key),
        vehicle=vehicle_type,
        fine_first=v.get("fine_first"),
        fine_repeat=v.get("fine_repeat"),
        currency="INR",
        note=v.get("note", ""),
        section=v.get("section", "MV Act 2019"),
        source=source,
        pay_portal=portal,
        extra_fields={k: val for k, val in v.items()
                      if k not in {"fine_first", "fine_repeat", "note", "section"}},
    )


def _challan_global(
    location: Location,
    violation_key: str,
    vehicle_type: str,
) -> ChallanResult | ChallanError:
    """Global (non-India) challan resolution."""
    country_data = COUNTRIES.get(location.country_code, {})
    region_data  = country_data.get("regions", {}).get(location.region_code or "", {})

    national_violations = country_data.get("violations", {})
    regional_violations = region_data.get("violations", {})

    if violation_key in regional_violations:
        v = regional_violations[violation_key]
        source = f"{region_data.get('name', location.region_code)} regional law"
        portal = region_data.get("portal", "")
    elif violation_key in national_violations:
        v      = national_violations[violation_key]
        source = f"{country_data.get('name', location.country_code)} national law"
        portal = country_data.get("portal", "")
    else:
        all_keys = list(national_violations.keys())
        return ChallanError(
            message=f"Violation '{_prettify(violation_key)}' not found for {location}.",
            suggestions=_suggest_violations(violation_key, all_keys),
        )

    return ChallanResult(
        location=location,
        violation=_prettify(violation_key),
        vehicle=vehicle_type,
        fine_first=v.get("fine_first"),
        fine_repeat=v.get("fine_repeat"),
        currency=country_data.get("currency", ""),
        note=v.get("note", ""),
        section=v.get("section", ""),
        source=source,
        pay_portal=portal,
        extra_fields={k: val for k, val in v.items()
                      if k not in {"fine_first", "fine_repeat", "note", "section"}},
    )


def _prettify(key: str) -> str:
    """Convert snake_case db key to Title Case readable string."""
    return key.replace("_", " ").title()


def _suggest_violations(query: str, keys: list[str]) -> list[str]:
    """Return a few close-match violation keys as suggestions."""
    q = query.replace("_", " ").lower()
    return [k for k in keys if any(word in k for word in q.split())][:4]
