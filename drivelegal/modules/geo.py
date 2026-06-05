"""
modules/geo.py
─────────────────────────────────────────────────────────────────────────────
Geo-fence / location resolver.

Resolves a free-text user query to a (country_code, region_code) tuple using
a purely offline keyword-matching approach — no GPS or network required.

Resolution priority:
  1. Explicit country name / alias  → country code
  2. Region/state/city name         → (country, state/region)
  3. Fallback                       → ("IN", None)  [India default]
─────────────────────────────────────────────────────────────────────────────
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
from ..data.india import STATES as INDIA_STATES
from ..data.global_db import COUNTRIES


# ─── Location result ──────────────────────────────────────────────────────────

@dataclass
class Location:
    country_code: str            # "IN", "US", "GB", "DE", "SG", "AU", "AE"
    region_code:  Optional[str]  # "MH", "CA", "TX", etc.  (None = national only)
    country_name: str
    region_name:  str            # Empty string if national only

    def __str__(self) -> str:
        if self.region_name:
            return f"{self.region_name}, {self.country_name}"
        return self.country_name


# ─── Country aliases ──────────────────────────────────────────────────────────

_COUNTRY_ALIASES: dict[str, str] = {
    # India
    "india": "IN", "bharat": "IN", "hindustan": "IN",
    # USA
    "usa": "US", "united states": "US", "america": "US", "us": "US",
    "united states of america": "US",
    # UK
    "uk": "GB", "united kingdom": "GB", "britain": "GB",
    "great britain": "GB", "england": "GB", "scotland": "GB", "wales": "GB",
    # Germany
    "germany": "DE", "deutschland": "DE", "german": "DE",
    # Singapore
    "singapore": "SG",
    # Australia
    "australia": "AU", "aussie": "AU",
    # UAE
    "uae": "AE", "united arab emirates": "AE", "dubai": "AE",
    "abu dhabi": "AE", "sharjah": "AE",
}

# ─── Region → (country, code) map — built once at import time ─────────────────

def _build_region_map() -> dict[str, tuple[str, str]]:
    """Return {alias_lower: (country_code, region_code)}."""
    result: dict[str, tuple[str, str]] = {}

    # India states
    for code, info in INDIA_STATES.items():
        result[info["name"].lower()] = ("IN", code)
        for city in info.get("cities", []):
            result[city.lower()] = ("IN", code)

    # Global regions
    for country_code, country_data in COUNTRIES.items():
        for region_code, region_info in country_data.get("regions", {}).items():
            result[region_info["name"].lower()] = (country_code, region_code)
            for city in region_info.get("cities", []):
                result[city.lower()] = (country_code, region_code)

    return result


_REGION_MAP: dict[str, tuple[str, str]] = _build_region_map()


# ─── Public resolver ──────────────────────────────────────────────────────────

def resolve_location(text: str) -> Location:
    """
    Parse free-text query and return a Location.

    Scanning order:
      1. Multi-word country aliases (longest match wins)
      2. Multi-word region / city aliases
      3. Single-word country aliases
      4. Single-word region / city
      5. Default → India national
    """
    lower = text.lower()

    # ── Pass 1: multi-word country aliases (try length 4 → 2) ────────────────
    for phrase_len in range(4, 1, -1):
        words = lower.split()
        for i in range(len(words) - phrase_len + 1):
            phrase = " ".join(words[i:i + phrase_len])
            if phrase in _COUNTRY_ALIASES:
                cc = _COUNTRY_ALIASES[phrase]
                return _make_location(cc, None)

    # ── Pass 2: multi-word region / city aliases ──────────────────────────────
    for phrase_len in range(4, 1, -1):
        words = lower.split()
        for i in range(len(words) - phrase_len + 1):
            phrase = " ".join(words[i:i + phrase_len])
            if phrase in _REGION_MAP:
                cc, rc = _REGION_MAP[phrase]
                return _make_location(cc, rc)

    # ── Pass 3: single-word country aliases ───────────────────────────────────
    for word in lower.split():
        word = word.strip(".,?!;:")
        if word in _COUNTRY_ALIASES:
            cc = _COUNTRY_ALIASES[word]
            return _make_location(cc, None)

    # ── Pass 4: single-word region / city ────────────────────────────────────
    for word in lower.split():
        word = word.strip(".,?!;:")
        if word in _REGION_MAP:
            cc, rc = _REGION_MAP[word]
            return _make_location(cc, rc)

    # ── Fallback ──────────────────────────────────────────────────────────────
    return _make_location("IN", None)


# ─── Internal helper ──────────────────────────────────────────────────────────

def _make_location(country_code: str, region_code: Optional[str]) -> Location:
    """Build a Location object from codes."""
    if country_code == "IN":
        country_name = "India"
        if region_code and region_code in INDIA_STATES:
            region_name = INDIA_STATES[region_code]["name"]
        else:
            region_name = ""
    else:
        country_data = COUNTRIES.get(country_code, {})
        country_name = country_data.get("name", country_code)
        if region_code:
            region_info = country_data.get("regions", {}).get(region_code, {})
            region_name = region_info.get("name", region_code)
        else:
            region_name = ""

    return Location(
        country_code=country_code,
        region_code=region_code,
        country_name=country_name,
        region_name=region_name,
    )
