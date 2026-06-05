"""
drivelegal/modules
──────────────────
Business-logic modules.

  geo       — offline geo-fence / location resolver
  challan   — fine calculator engine (geo-fenced, vehicle-type-aware)
  laws      — speed limits, documents, portals
  emergency — emergency contacts
  intent    — query classifier and main dispatcher
"""
from .geo import resolve_location, Location
from .challan import calculate_challan, list_all_violations, detect_violation, detect_vehicle
from .laws import get_speed_limit, get_required_documents, get_echallan_portal
from .emergency import get_emergency_contacts
from .intent import handle, classify, Intent

__all__ = [
    "resolve_location", "Location",
    "calculate_challan", "list_all_violations", "detect_violation", "detect_vehicle",
    "get_speed_limit", "get_required_documents", "get_echallan_portal",
    "get_emergency_contacts",
    "handle", "classify", "Intent",
]
