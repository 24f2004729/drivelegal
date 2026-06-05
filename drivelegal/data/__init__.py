"""
drivelegal/data
───────────────
Offline traffic-law databases.

  india     — MV Act 2019 + 8 state overrides
  global_db — USA (4 states), UK, Germany, Singapore, Australia, UAE
"""
from .india import (
    SPEED_LIMITS as INDIA_SPEED_LIMITS,
    NATIONAL_VIOLATIONS as INDIA_VIOLATIONS,
    REQUIRED_DOCUMENTS as INDIA_DOCUMENTS,
    ECHALLAN_PORTALS,
    EMERGENCY_NUMBERS as INDIA_EMERGENCY,
    STATES as INDIA_STATES,
)
from .global_db import COUNTRIES

__all__ = [
    "INDIA_SPEED_LIMITS",
    "INDIA_VIOLATIONS",
    "INDIA_DOCUMENTS",
    "ECHALLAN_PORTALS",
    "INDIA_EMERGENCY",
    "INDIA_STATES",
    "COUNTRIES",
]
