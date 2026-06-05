"""
modules/emergency.py
─────────────────────────────────────────────────────────────────────────────
Emergency contact resolver.

Returns location-specific emergency numbers — fully offline.
─────────────────────────────────────────────────────────────────────────────
"""

from __future__ import annotations
from ..modules.geo import Location
from ..data.india import EMERGENCY_NUMBERS as INDIA_EMERGENCY, STATES as INDIA_STATES
from ..data.global_db import COUNTRIES


def get_emergency_contacts(location: Location) -> dict[str, str]:
    """
    Return {service: number} dict for the given location.

    For India, merges national numbers with state helpline if available.
    """
    if location.country_code == "IN":
        contacts = dict(INDIA_EMERGENCY)
        # Add state-specific helpline if available
        if location.region_code and location.region_code in INDIA_STATES:
            state_helpline = INDIA_STATES[location.region_code].get("helpline")
            if state_helpline:
                state_name = INDIA_STATES[location.region_code]["name"]
                contacts[f"{state_name} traffic helpline"] = state_helpline
        return contacts

    country_data = COUNTRIES.get(location.country_code, {})
    contacts = dict(country_data.get("emergency", {
        "note": "Emergency numbers unavailable. Dial your local emergency services."
    }))

    # Add region helpline if available
    if location.region_code:
        region_data    = country_data.get("regions", {}).get(location.region_code, {})
        region_helpline = region_data.get("helpline", "")
        if region_helpline:
            contacts[f"{region_data.get('name', location.region_code)} helpline"] = region_helpline

    return contacts
