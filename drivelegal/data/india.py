"""
data/india.py
─────────────────────────────────────────────────────────────────────────────
Offline database: India national traffic laws + state-level overrides.

Sources:
  • Motor Vehicles (Amendment) Act 2019 (MV Act)
  • Ministry of Road Transport and Highways (MoRTH) circulars
  • State traffic police official portals (2024 figures)
─────────────────────────────────────────────────────────────────────────────
"""

# ─── Speed limits (km/h) ──────────────────────────────────────────────────────
# Ref: MoRTH notification S.O. 1522(E), April 2018 + MV Act 2019 Section 112

SPEED_LIMITS: dict = {
    "expressway": {
        "car":            120,
        "bike":            80,
        "heavy_vehicle":   60,
        "three_wheeler":   50,
        "auto_rickshaw":   50,
    },
    "national_highway": {
        "car":            100,
        "bike":            80,
        "heavy_vehicle":   60,
        "three_wheeler":   50,
        "auto_rickshaw":   50,
    },
    "state_highway": {
        "car":             80,
        "bike":            60,
        "heavy_vehicle":   50,
        "three_wheeler":   40,
        "auto_rickshaw":   40,
    },
    "urban":  {          # Municipal / city road
        "car":             70,
        "bike":            60,
        "heavy_vehicle":   40,
        "three_wheeler":   35,
        "auto_rickshaw":   35,
    },
    "school_zone": {
        "car":             25,
        "bike":            25,
        "heavy_vehicle":   25,
        "three_wheeler":   25,
        "auto_rickshaw":   25,
    },
}

# ─── National violations & fines (INR) ───────────────────────────────────────
# Ref: MV (Amendment) Act 2019 — Sections 177–210B

NATIONAL_VIOLATIONS: dict = {
    "drunk_driving": {
        "fine_first":   10_000,
        "fine_repeat":  15_000,
        "imprisonment": "6 months (first) / 2 years (repeat)",
        "section":      "MV Act §185",
        "note":         "BAC > 30 mg/100 ml blood. Zero tolerance for commercial vehicle drivers.",
    },
    "over_speeding_lmv": {
        "fine_first":    1_000,
        "fine_repeat":   2_000,
        "section":       "MV Act §183(1)",
        "note":          "LMV (Light Motor Vehicle). Licence suspension possible for repeat.",
    },
    "over_speeding_hmv": {
        "fine_first":    2_000,
        "fine_repeat":   4_000,
        "section":       "MV Act §183(2)",
        "note":          "HMV (Heavy Motor Vehicle).",
    },
    "red_light_jumping": {
        "fine_first":    1_000,
        "fine_repeat":   5_000,
        "licence_action":"3-month suspension for repeat",
        "section":       "MV Act §177",
    },
    "no_helmet": {
        "fine_first":    1_000,
        "licence_action":"Disqualification for 3 months",
        "section":       "MV Act §129 r/w §194D",
        "note":          "Applies to rider and pillion. IS:4151 certified helmet mandatory.",
    },
    "no_seatbelt": {
        "fine_first":    1_000,
        "section":       "MV Act §194B",
        "note":          "Driver + all passengers. Child restraint mandatory for children under 14.",
    },
    "mobile_phone_driving": {
        "fine_first":    1_000,
        "fine_repeat":   5_000,
        "section":       "MV Act §184",
        "note":          "Handheld use. Hands-free is permitted.",
    },
    "dangerous_driving": {
        "fine_first":    1_000,
        "fine_repeat":   5_000,
        "imprisonment":  "1 year (first) / 2 years (repeat)",
        "section":       "MV Act §184",
    },
    "without_valid_licence": {
        "fine_first":    5_000,
        "imprisonment":  "3 months",
        "section":       "MV Act §181",
        "note":          "Driving without a licence or with expired licence.",
    },
    "overloading_passengers": {
        "fine_per_extra_passenger": 1_000,
        "fine_first":    1_000,
        "section":       "MV Act §194A",
        "note":          "Fine of ₹1,000 per extra passenger above permitted seating.",
    },
    "no_insurance": {
        "fine_first":    2_000,
        "fine_repeat":   4_000,
        "imprisonment":  "3 months",
        "section":       "MV Act §196",
        "note":          "Third-party insurance mandatory under MV Act §146.",
    },
    "wrong_side_driving": {
        "fine_first":      500,
        "section":         "MV Act §177",
    },
    "not_giving_way_to_ambulance": {
        "fine_first":    10_000,
        "section":       "MV Act §194E",
        "note":          "Criminal liability possible for causing delay to emergency vehicle.",
    },
    "overloading_goods": {
        "fine_first":    20_000,
        "fine_per_extra_tonne": 2_000,
        "section":       "MV Act §194(1)",
        "note":          "Additional ₹2,000 per extra tonne over permitted GVW.",
    },
    "no_pollution_certificate": {
        "fine_first":    1_000,
        "fine_repeat":   2_000,
        "section":       "MV Act §190(2)",
        "note":          "Valid PUC (Pollution Under Control) certificate mandatory.",
    },
    "racing_on_road": {
        "fine_first":    5_000,
        "imprisonment":  "1 year",
        "section":       "MV Act §189",
    },
    "juvenile_driving": {
        "fine_guardian": 25_000,
        "imprisonment_guardian": "3 years",
        "licence_action": "Vehicle owner/guardian loses licence for 3 years",
        "section":        "MV Act §199A",
        "note":           "Vehicle registered to guardian/owner; juvenile treated under JJ Act.",
    },
    "triple_riding": {
        "fine_first":    1_000,
        "section":       "MV Act §128",
        "note":          "Two-wheelers: maximum 2 persons (including rider).",
    },
    "no_rc": {
        "fine_first":    2_000,
        "section":       "MV Act §192",
        "note":          "Driving without valid Registration Certificate.",
    },
    "using_horn_in_silent_zone": {
        "fine_first":    1_000,
        "section":       "MV Act §190(2)",
        "note":          "Hospital zones, courts, schools designated as silent zones.",
    },
    "not_wearing_reflective_jacket": {
        "fine_first":      500,
        "section":         "MV Act §177",
        "note":            "Mandatory for two-wheelers at night on highways.",
    },
}

# ─── Required documents ───────────────────────────────────────────────────────

REQUIRED_DOCUMENTS: list = [
    "Driving Licence (DL) — physical or DigiLocker digital copy",
    "Vehicle Registration Certificate (RC)",
    "Third-Party Insurance Certificate (valid)",
    "Pollution Under Control (PUC) Certificate",
    "Fitness Certificate (for commercial vehicles)",
    "Permit (for commercial transport vehicles)",
]

# ─── E-Challan portals ───────────────────────────────────────────────────────

ECHALLAN_PORTALS: dict = {
    "national":  "https://echallan.parivahan.gov.in",
    "vahan":     "https://vahan.parivahan.gov.in",
    "mparivahan":"https://mparivahan.gov.in",
}

# ─── Emergency numbers ────────────────────────────────────────────────────────

EMERGENCY_NUMBERS: dict = {
    "police":           "100",
    "ambulance":        "108",
    "fire":             "101",
    "national_emergency":"112",
    "highway_helpline": "1033",
    "road_accident":    "1073",
    "women_helpline":   "1091",
}

# ─── State-level overrides ───────────────────────────────────────────────────
# Each state entry may override: violations, speed_limits, portals, emergency

STATES: dict = {
    "MH": {
        "name":      "Maharashtra",
        "cities":    ["mumbai", "pune", "nagpur", "nashik", "thane", "aurangabad"],
        "authority": "Maharashtra Traffic Police (MTP)",
        "violations": {
            "no_helmet": {
                "fine_first": 1_000,
                "note":       "Mumbai: strict on-spot challan; no exemptions for short distances.",
            },
            "no_parking": {
                "fine_first": 1_000,
                "note":       "Mumbai: additional towing fee ₹850–₹2,200 depending on vehicle size.",
            },
            "triple_riding": {
                "fine_first": 1_000,
                "note":       "Strictly enforced on Mumbai arterial roads.",
            },
            "no_seatbelt": {
                "fine_first": 1_000,
                "note":       "Rear passengers also checked in Mumbai.",
            },
        },
        "portal":    "https://mahatrafficechallan.gov.in",
        "helpline":  "1800-233-4444",
    },

    "DL": {
        "name":      "Delhi",
        "cities":    ["delhi", "new delhi", "noida", "gurgaon", "gurugram", "faridabad"],
        "authority": "Delhi Traffic Police",
        "violations": {
            "odd_even_violation": {
                "fine_first": 2_000,
                "note":       "During odd-even scheme days. Exemptions: women drivers alone, CNG/electric vehicles.",
            },
            "no_parking": {
                "fine_first": 2_000,
                "note":       "Towing: ₹1,500 additional. Clamping: ₹1,000.",
            },
            "red_light_jumping": {
                "fine_first": 1_000,
                "note":       "900+ ITMS camera junctions across Delhi.",
            },
            "no_helmet": {
                "fine_first": 1_000,
                "note":       "Strict enforcement. Pillion passengers must also wear helmet.",
            },
            "no_seatbelt": {
                "fine_first": 1_000,
                "note":       "Front and rear seat passengers.",
            },
            "drunk_driving": {
                "fine_first":  10_000,
                "note":        "Breath analyser at 90+ points across Delhi.",
            },
        },
        "portal":   "https://echallan.parivahan.gov.in",
        "helpline": "1800-11-0009",
        "note":     "BS-III petrol/diesel vehicles banned during severe pollution alerts (AQI > 400).",
    },

    "KA": {
        "name":      "Karnataka",
        "cities":    ["bengaluru", "bangalore", "mysuru", "mysore", "hubli", "mangaluru"],
        "authority": "Karnataka State Police – Traffic Wing",
        "violations": {
            "no_helmet": {
                "fine_first": 500,
                "note":       "Bengaluru: ITMS-enforced; strict on Outer Ring Road and NH corridors.",
            },
            "no_parking": {
                "fine_first": 500,
                "note":       "Bengaluru: towing fee ₹500–₹1,500 depending on vehicle.",
            },
            "lane_violation": {
                "fine_first": 1_000,
                "note":       "Bengaluru expressways and flyovers: camera enforced.",
            },
            "mobile_phone_driving": {
                "fine_first": 1_000,
                "note":       "Bengaluru: AI-based camera detection at major junctions.",
            },
        },
        "portal":   "https://ksp.gov.in",
        "helpline": "112",
    },

    "TN": {
        "name":      "Tamil Nadu",
        "cities":    ["chennai", "coimbatore", "madurai", "trichy", "tiruchirappalli", "salem"],
        "authority": "Tamil Nadu Traffic Police",
        "violations": {
            "no_helmet": {
                "fine_first": 500,
                "note":       "Chennai: enforced near signal junctions and arterial roads.",
            },
            "over_speeding_lmv": {
                "fine_first": 800,
                "note":       "ECR and OMR corridors: CCTV speed-camera enforcement.",
            },
            "no_seatbelt": {
                "fine_first": 500,
            },
            "drunk_driving": {
                "fine_first":  10_000,
                "note":        "Breath analysers at 150+ checkpoints nightly.",
            },
        },
        "portal":   "https://www.tnpolice.gov.in",
        "helpline": "1800-425-0999",
    },

    "UP": {
        "name":      "Uttar Pradesh",
        "cities":    ["lucknow", "noida", "agra", "varanasi", "kanpur", "prayagraj", "allahabad"],
        "authority": "Uttar Pradesh Traffic Police",
        "violations": {
            "over_speeding_lmv": {
                "fine_first": 1_000,
                "note":       "Agra-Lucknow Expressway: ₹2,000 fine; heavy vehicles ₹4,000.",
            },
            "no_helmet": {
                "fine_first": 1_000,
            },
            "drunk_driving": {
                "fine_first":  10_000,
                "note":        "Zero tolerance on Yamuna Expressway and Agra-Lucknow Expressway.",
            },
            "overloading_goods": {
                "fine_first": 20_000,
                "note":       "Weigh bridges on all expressways; vehicles impounded on repeat.",
            },
        },
        "portal":   "https://uppolice.gov.in",
        "helpline": "1800-180-0151",
    },

    "RJ": {
        "name":      "Rajasthan",
        "cities":    ["jaipur", "jodhpur", "udaipur", "kota", "ajmer"],
        "authority": "Rajasthan Police – Traffic",
        "violations": {
            "no_helmet": {
                "fine_first": 1_000,
            },
            "drunk_driving": {
                "fine_first": 10_000,
                "note":       "Strict enforcement on NH-48 and NH-58.",
            },
        },
        "portal":   "https://police.rajasthan.gov.in",
        "helpline": "112",
    },

    "GJ": {
        "name":      "Gujarat",
        "cities":    ["ahmedabad", "surat", "vadodara", "rajkot", "gandhinagar"],
        "authority": "Gujarat Traffic Police",
        "violations": {
            "no_helmet": {
                "fine_first": 1_000,
            },
            "drunk_driving": {
                "fine_first": 10_000,
                "note":       "Gujarat is a dry state; alcohol possession is itself an offence.",
            },
        },
        "portal":   "https://www.gujaratpolice.gov.in",
        "helpline": "1800-233-1522",
    },

    "WB": {
        "name":      "West Bengal",
        "cities":    ["kolkata", "calcutta", "howrah", "durgapur", "asansol", "siliguri"],
        "authority": "Kolkata Traffic Police / West Bengal Police",
        "violations": {
            "no_helmet": {
                "fine_first": 1_000,
            },
            "no_parking": {
                "fine_first": 500,
                "note":       "Kolkata: towing charges ₹450–₹1,200.",
            },
        },
        "portal":   "https://www.kolkatatrafficpolice.gov.in",
        "helpline": "1073",
    },

    "TS": {
        "name":      "Telangana",
        "cities":    ["hyderabad", "secunderabad", "warangal", "nizamabad"],
        "authority": "Telangana Traffic Police",
        "violations": {
            "no_helmet": {
                "fine_first": 1_000,
                "note":       "Hyderabad: enforced by AI-based camera system (TSIIC CCTV network).",
            },
            "drunk_driving": {
                "fine_first": 10_000,
            },
            "mobile_phone_driving": {
                "fine_first": 1_000,
                "note":       "AI camera-based detection at 700+ junctions in Hyderabad.",
            },
        },
        "portal":   "https://www.tspolice.gov.in",
        "helpline": "100",
    },
}
