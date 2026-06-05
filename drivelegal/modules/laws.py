"""
modules/laws.py
─────────────────────────────────────────────────────────────────────────────
Speed limit and traffic law lookup module.

Provides:
  - get_speed_limit(location, road_type, vehicle_type)
  - get_required_documents(location)
  - get_echallan_portal(location)
  - get_country_overview(location) — full law summary for a location
─────────────────────────────────────────────────────────────────────────────
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Optional

from ..modules.geo import Location
from ..data.india import (
    SPEED_LIMITS as INDIA_SPEED_LIMITS,
    REQUIRED_DOCUMENTS as INDIA_DOCUMENTS,
    ECHALLAN_PORTALS,
)
from ..data.global_db import COUNTRIES


# ─── Road type aliases ────────────────────────────────────────────────────────

_ROAD_ALIASES: dict[str, str] = {
    # India
    "expressway":         "expressway",
    "freeway":            "expressway",
    "nh":                 "national_highway",
    "national highway":   "national_highway",
    "national_highway":   "national_highway",
    "sh":                 "state_highway",
    "state highway":      "state_highway",
    "state_highway":      "state_highway",
    "urban":              "urban",
    "city":               "urban",
    "town":               "urban",
    "municipal":          "urban",
    "school zone":        "school_zone",
    "school_zone":        "school_zone",
    "school":             "school_zone",
    "residential":        "residential",
    "zone 30":            "zone_30",
    "30 zone":            "zone_30",
    "shared zone":        "shared_zone",
    # UK
    "motorway":           "motorway",
    "dual carriageway":   "dual_carriageway",
    "single carriageway": "single_carriageway",
    # USA
    "interstate":         "interstate",
    "highway":            "us_highway",
    "us highway":         "us_highway",
    # Germany
    "autobahn":           "autobahn",
    "bundesstrasse":      "bundesstrasse",
    "federal road":       "bundesstrasse",
    # Australia
    "rural highway":      "rural_highway",
    # UAE
    "uae highway":        "highway",
}


# ─── Result types ─────────────────────────────────────────────────────────────

@dataclass
class SpeedLimitResult:
    location:    Location
    road_type:   str
    vehicle:     str
    limit:       Optional[int]   # None = no general limit (e.g. Autobahn)
    unit:        str             # "km/h" or "mph"
    note:        str

    def display(self) -> str:
        if self.limit is None:
            return f"No general limit ({self.note})" if self.note else "No general limit"
        return f"{self.limit} {self.unit}"


# ─── Public API ───────────────────────────────────────────────────────────────

def detect_road_type(text: str) -> str:
    """Extract road type from query text, default 'urban'."""
    lower = text.lower()
    # Longest match first
    for phrase_len in range(3, 0, -1):
        words = lower.split()
        for i in range(len(words) - phrase_len + 1):
            phrase = " ".join(words[i:i + phrase_len])
            if phrase in _ROAD_ALIASES:
                return _ROAD_ALIASES[phrase]
    return "urban"


def get_speed_limit(
    location: Location,
    road_type: str,
    vehicle_type: str,
) -> SpeedLimitResult | dict:
    """
    Return speed limit for a location / road / vehicle combination.

    Returns SpeedLimitResult on success, or an error dict on failure.
    """
    if location.country_code == "IN":
        limits_map = INDIA_SPEED_LIMITS
        unit       = "km/h"
    else:
        country_data = COUNTRIES.get(location.country_code, {})
        limits_map   = country_data.get("speed_limits", {})
        unit         = "mph" if country_data.get("speed_unit") == "mph" else "km/h"

    road_limits = limits_map.get(road_type)
    if road_limits is None:
        available = list(limits_map.keys())
        return {
            "error": f"Road type '{road_type}' not in database for {location}.",
            "available_road_types": available,
        }

    # Special case: Autobahn note
    if "note" in road_limits and road_limits.get(vehicle_type) is None:
        return SpeedLimitResult(
            location=location, road_type=road_type, vehicle=vehicle_type,
            limit=None, unit=unit,
            note=road_limits.get("note", ""),
        )

    limit = road_limits.get(vehicle_type) or road_limits.get("car")
    note  = road_limits.get("note", "")

    return SpeedLimitResult(
        location=location, road_type=road_type, vehicle=vehicle_type,
        limit=limit, unit=unit, note=note,
    )


def get_required_documents(location: Location) -> list[str]:
    """Return list of documents a driver must carry in this jurisdiction."""
    if location.country_code == "IN":
        return INDIA_DOCUMENTS
    return COUNTRIES.get(location.country_code, {}).get("documents", [
        "Valid Driving Licence",
        "Vehicle Registration",
        "Insurance Certificate",
    ])


def get_echallan_portal(location: Location) -> dict[str, str]:
    """
    Return relevant e-challan / payment portal URLs for a location.
    Returns a dict {label: url}.
    """
    if location.country_code != "IN":
        country_data = COUNTRIES.get(location.country_code, {})
        portal = country_data.get("portal", "")
        region_portal = ""
        if location.region_code:
            region_data   = country_data.get("regions", {}).get(location.region_code, {})
            region_portal = region_data.get("portal", "")
        result = {}
        if region_portal:
            result[f"{location.region_name} portal"] = region_portal
        if portal:
            result[f"{location.country_name} national"] = portal
        return result or {"note": "No online payment portal found. Visit your local traffic authority."}

    # India
    result = {"National (Parivahan)": ECHALLAN_PORTALS["national"]}
    if location.region_code:
        state_data = __import__(
            "drivelegal.data.india", fromlist=["STATES"]
        ).STATES.get(location.region_code, {})
        state_portal = state_data.get("portal", "")
        if state_portal and state_portal != ECHALLAN_PORTALS["national"]:
            state_name = state_data.get("name", location.region_code)
            result[f"{state_name} portal"] = state_portal
    result["mParivahan (App)"] = ECHALLAN_PORTALS["mparivahan"]
    return result


def get_country_overview(location: Location) -> dict:
    """
    Return a full overview dict for a location:
    speed_limits, top violations, documents, emergency, portals.
    """
    from ..data.india import (
        NATIONAL_VIOLATIONS, EMERGENCY_NUMBERS as INDIA_EMERGENCY
    )
    from ..modules.emergency import get_emergency_contacts

    if location.country_code == "IN":
        violations = NATIONAL_VIOLATIONS
        currency   = "INR"
        unit       = "km/h"
        speed_limits = INDIA_SPEED_LIMITS
    else:
        country_data = COUNTRIES.get(location.country_code, {})
        violations   = country_data.get("violations", {})
        currency     = country_data.get("currency", "")
        unit         = "mph" if country_data.get("speed_unit") == "mph" else "km/h"
        speed_limits = country_data.get("speed_limits", {})

    docs = get_required_documents(location)
    emrg = get_emergency_contacts(location)
    portals = get_echallan_portal(location)

    return {
        "location":     str(location),
        "currency":     currency,
        "speed_unit":   unit,
        "speed_limits": speed_limits,
        "violations":   violations,
        "documents":    docs,
        "emergency":    emrg,
        "portals":      portals,
    }
