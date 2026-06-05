"""
data/global_db.py
─────────────────────────────────────────────────────────────────────────────
Offline database: Traffic laws for USA, UK, Germany, Singapore, Australia, UAE.

Each country entry follows the schema:
  {
    "name":        str,
    "currency":    str,
    "speed_unit":  "kmh" | "mph",
    "speed_limits": { road_type: { vehicle_type: int|None } },
    "violations":   { key: { fine_first, fine_repeat?, note?, section? } },
    "documents":   [str, ...],
    "emergency":   { service: number_str },
    "regions":     { code: { name, cities, violations?, portals? } },  # optional
  }
─────────────────────────────────────────────────────────────────────────────
"""

COUNTRIES: dict = {

    # ─── United States ────────────────────────────────────────────────────────
    "US": {
        "name":       "United States",
        "currency":   "USD",
        "speed_unit": "mph",
        "speed_limits": {
            "interstate": {
                "car":           75,
                "bike":          75,
                "heavy_vehicle": 65,
                "truck":         65,
            },
            "us_highway": {
                "car":           65,
                "bike":          65,
                "heavy_vehicle": 55,
            },
            "urban": {
                "car":           35,
                "bike":          35,
                "heavy_vehicle": 35,
            },
            "residential": {
                "car":           25,
                "bike":          25,
                "heavy_vehicle": 25,
            },
            "school_zone": {
                "car":           20,
                "bike":          20,
                "heavy_vehicle": 15,
            },
        },
        "violations": {
            "drunk_driving": {
                "fine_first":    2_000,
                "fine_repeat":  10_000,
                "imprisonment":  "Up to 6 months (first); up to 5 years (repeat)",
                "note":          "BAC ≥ 0.08% (0.04% for commercial; 0.00% for under-21 in most states). DUI/DWI laws.",
            },
            "over_speeding": {
                "fine_first":    150,
                "note":          "Varies by state and mph over limit. School/work zone: double fines.",
            },
            "no_seatbelt": {
                "fine_first":    100,
                "note":          "Primary or secondary enforcement varies by state. $250–$500 for child violations.",
            },
            "texting_while_driving": {
                "fine_first":    150,
                "fine_repeat": 10_000,
                "note":          "Hands-free laws in most states. Up to $10,000 (commercial drivers).",
            },
            "red_light_jumping": {
                "fine_first":    250,
                "note":          "Camera-issued tickets: $100–$500 depending on jurisdiction.",
            },
            "no_insurance": {
                "fine_first":    500,
                "note":          "Licence suspension + SR-22 filing requirement.",
            },
            "reckless_driving": {
                "fine_first":    250,
                "imprisonment":  "Up to 1 year (criminal charge in most states)",
                "note":          "Criminal misdemeanour in most states.",
            },
            "hit_and_run": {
                "fine_first":    2_500,
                "imprisonment":  "Up to 15 years (felony if injury/death)",
                "note":          "Mandatory to stop, provide information and assistance.",
            },
        },
        "documents": [
            "Driver's License (valid)",
            "Vehicle Registration",
            "Proof of Insurance (Insurance ID Card)",
        ],
        "emergency": {
            "police":    "911",
            "ambulance": "911",
            "fire":      "911",
            "highway_patrol": "911",
        },
        "regions": {
            "CA": {
                "name":   "California",
                "cities": ["los angeles", "san francisco", "san diego", "sacramento", "san jose"],
                "authority": "California Highway Patrol (CHP) / LAPD",
                "violations": {
                    "over_speeding": {
                        "fine_first": 490,
                        "note":       "1–15 mph over limit. +1 point on driving record. Doubles in construction/school zones.",
                    },
                    "no_seatbelt": {
                        "fine_first": 162,
                        "note":       "All occupants; child safety seat violations: up to $500.",
                    },
                    "mobile_phone_driving": {
                        "fine_first": 162,
                        "note":       "Hands-free required. First offence; repeat: higher fines + points.",
                    },
                    "drunk_driving": {
                        "fine_first": 2_000,
                        "note":       "BAC ≥ 0.08%. Admin licence suspension 4 months (first).",
                    },
                    "reckless_driving": {
                        "fine_first": 1_000,
                        "imprisonment": "5–90 days",
                        "note":       "Criminal charge; up to $1,000 fine.",
                    },
                },
                "portal":   "https://www.dmv.ca.gov",
                "helpline": "800-777-0133",
            },
            "TX": {
                "name":   "Texas",
                "cities": ["houston", "dallas", "austin", "san antonio", "fort worth"],
                "authority": "Texas Department of Public Safety (DPS)",
                "violations": {
                    "over_speeding": {
                        "fine_first": 200,
                        "note":       "School zone: doubles; construction zone: triples.",
                    },
                    "no_seatbelt": {
                        "fine_first": 200,
                        "note":       "Secondary enforcement. $250 for child violations.",
                    },
                    "no_insurance": {
                        "fine_first": 350,
                        "fine_repeat": 1_000,
                        "note":       "Licence suspension on repeat.",
                    },
                    "drunk_driving": {
                        "fine_first": 2_000,
                        "note":       "DWI. BAC ≥ 0.08%. Surcharge up to $2,000/year for 3 years.",
                    },
                },
                "portal":   "https://www.dps.texas.gov",
                "helpline": "512-424-2000",
            },
            "NY": {
                "name":   "New York",
                "cities": ["new york", "nyc", "brooklyn", "manhattan", "queens", "bronx", "buffalo"],
                "authority": "New York State Police / NYPD",
                "violations": {
                    "over_speeding": {
                        "fine_first": 393,
                        "note":       "1–10 mph over limit. School zone: $286–$1,136.",
                    },
                    "no_seatbelt": {
                        "fine_first": 50,
                        "note":       "Driver $50; passengers $25. Child seat: up to $100.",
                    },
                    "mobile_phone_driving": {
                        "fine_first": 200,
                        "note":       "5 points on licence. New drivers lose licence.",
                    },
                    "drunk_driving": {
                        "fine_first": 1_000,
                        "note":       "DWI: BAC ≥ 0.08%. DWAI: BAC 0.05–0.07%: $300–$500.",
                    },
                },
                "portal":   "https://dmv.ny.gov",
                "helpline": "518-486-9786",
            },
            "FL": {
                "name":   "Florida",
                "cities": ["miami", "orlando", "tampa", "jacksonville", "st. petersburg"],
                "authority": "Florida Highway Patrol (FHP)",
                "violations": {
                    "over_speeding": {
                        "fine_first": 216,
                        "note":       "Up to 15 mph over. 50+ mph over: criminal charge.",
                    },
                    "no_seatbelt": {
                        "fine_first": 30,
                        "note":       "Secondary enforcement for adults; primary for under-18.",
                    },
                    "drunk_driving": {
                        "fine_first": 1_000,
                        "note":       "DUI. BAC ≥ 0.08%. 6-month licence suspension.",
                    },
                },
                "portal":   "https://www.flhsmv.gov",
                "helpline": "850-617-2000",
            },
        },
    },

    # ─── United Kingdom ───────────────────────────────────────────────────────
    "GB": {
        "name":       "United Kingdom",
        "currency":   "GBP",
        "speed_unit": "mph",
        "speed_limits": {
            "motorway": {
                "car":           70,
                "bike":          70,
                "heavy_vehicle": 60,
            },
            "dual_carriageway": {
                "car":           70,
                "bike":          70,
                "heavy_vehicle": 60,
            },
            "single_carriageway": {
                "car":           60,
                "bike":          60,
                "heavy_vehicle": 50,
            },
            "urban": {
                "car":           30,
                "bike":          30,
                "heavy_vehicle": 30,
            },
            "school_zone": {
                "car":           20,
                "bike":          20,
                "heavy_vehicle": 20,
            },
        },
        "violations": {
            "drunk_driving": {
                "fine_first":    2_500,
                "imprisonment":  "Up to 6 months; unlimited fine in court",
                "note":          "Limit: 80mg/100ml blood (35µg breath). Minimum 12-month ban.",
                "section":       "Road Traffic Act 1988 §5",
            },
            "over_speeding": {
                "fine_first":    100,
                "note":          "Band A (minor): 25–75% weekly income. Band C (serious): 125–175% weekly income + possible disqualification. Max £2,500 on motorway.",
            },
            "no_insurance": {
                "fine_first":    300,
                "note":          "6 penalty points + up to unlimited fine in court. Fixed penalty: £300 + 6 points.",
            },
            "mobile_phone_driving": {
                "fine_first":    200,
                "note":          "£200 + 6 penalty points. New drivers (< 2 years) lose licence. Hands-free required.",
            },
            "no_seatbelt": {
                "fine_first":    100,
                "note":          "Up to £500 in court. Driver responsible for child passengers.",
            },
            "red_light_jumping": {
                "fine_first":    100,
                "note":          "3 penalty points; up to £1,000 in court.",
            },
            "dangerous_driving": {
                "fine_first":    2_500,
                "imprisonment":  "Up to 2 years; unlimited fine",
                "note":          "Disqualification minimum 12 months.",
            },
            "no_mot": {
                "fine_first":    1_000,
                "note":          "Annual MOT test mandatory for vehicles > 3 years old.",
            },
            "using_phone_gps_driving": {
                "fine_first":    200,
                "note":          "Includes GPS devices held in hand. Must be mounted on a holder.",
            },
        },
        "documents": [
            "UK Driving Licence (photocard)",
            "V5C Vehicle Registration Document",
            "Motor Insurance Certificate",
            "MOT Certificate (vehicles > 3 years old)",
            "Road Tax (Vehicle Excise Duty) — digital only",
        ],
        "emergency": {
            "police":         "999",
            "ambulance":      "999",
            "fire":           "999",
            "non_emergency":  "101",
            "highways_england": "0300 123 5000",
        },
    },

    # ─── Germany ──────────────────────────────────────────────────────────────
    "DE": {
        "name":       "Germany",
        "currency":   "EUR",
        "speed_unit": "kmh",
        "speed_limits": {
            "autobahn": {
                "car":            None,   # No general limit (advisory: 130)
                "bike":           None,
                "heavy_vehicle":  80,
                "note":           "Advisory (Richtgeschwindigkeit): 130 km/h. No general speed limit for cars.",
            },
            "bundesstrasse": {   # Federal road outside towns
                "car":            100,
                "bike":           100,
                "heavy_vehicle":   80,
            },
            "urban": {
                "car":             50,
                "bike":            50,
                "heavy_vehicle":   50,
            },
            "zone_30": {         # Residential 30-zone
                "car":             30,
                "bike":            30,
                "heavy_vehicle":   30,
            },
            "school_zone": {
                "car":             10,
                "bike":            10,
                "heavy_vehicle":   10,
            },
        },
        "violations": {
            "over_speeding_urban_1_10": {
                "fine_first":     20,
                "note":           "Urban: 1–10 km/h over limit.",
            },
            "over_speeding_urban_11_15": {
                "fine_first":     40,
                "note":           "Urban: 11–15 km/h over. +1 Flensburg point.",
            },
            "over_speeding_urban_16_20": {
                "fine_first":     60,
                "note":           "Urban: 16–20 km/h over. +1 point.",
            },
            "over_speeding_urban_21_25": {
                "fine_first":    100,
                "note":           "Urban: 21–25 km/h. +1 point.",
            },
            "over_speeding_urban_26_30": {
                "fine_first":    150,
                "note":           "Urban: 26–30 km/h over. +1 point.",
            },
            "over_speeding_urban_31_40": {
                "fine_first":    200,
                "note":           "Urban: 31–40 km/h. +1 point. Possible 1-month driving ban.",
            },
            "over_speeding_urban_over40": {
                "fine_first":    400,
                "note":           "Urban: >40 km/h over. +2 points. 1-month driving ban.",
            },
            "over_speeding_autobahn_over20": {
                "fine_first":     80,
                "note":           "Autobahn: >20 km/h over advisory (130). Advisory only, not legally binding.",
            },
            "drunk_driving_0_5_to_1_09": {
                "fine_first":    500,
                "note":           "BAC 0.5–1.09 ‰: First offence. +2 Flensburg pts. 1-month ban.",
            },
            "drunk_driving_over_1_09": {
                "fine_first":  2_500,
                "imprisonment": "Up to 1 year (criminal offence)",
                "note":         "BAC ≥ 1.1 ‰: Criminal charge. Licence withdrawal.",
            },
            "no_seatbelt": {
                "fine_first":     30,
                "note":           "Driver + each passenger. No demerit points.",
            },
            "mobile_phone_driving": {
                "fine_first":    100,
                "note":           "+1 Flensburg point. Hands-free is permitted.",
            },
            "red_light_under_1s": {
                "fine_first":     90,
                "note":           "Red less than 1 second. +1 point.",
            },
            "red_light_over_1s": {
                "fine_first":    240,
                "note":           "Red over 1 second. +2 points. 1-month driving ban.",
            },
            "no_insurance": {
                "fine_first":     0,  # Criminal offence — no fixed fine
                "note":           "Criminal offence (§6 PflVG). Up to 1 year imprisonment or unlimited fine.",
            },
        },
        "documents": [
            "Führerschein (EU Driving Licence)",
            "Fahrzeugschein (Vehicle Registration — Zulassungsbescheinigung Teil I)",
            "Fahrzeugbrief (Vehicle Title — Zulassungsbescheinigung Teil II, kept at home)",
            "Kfz-Versicherungsnachweis (Insurance Certificate)",
            "Hauptuntersuchung (TÜV Certificate — biennial inspection)",
        ],
        "emergency": {
            "police":   "110",
            "ambulance":"112",
            "fire":     "112",
            "adac_breakdown": "0800 5 10 11 12",
        },
    },

    # ─── Singapore ────────────────────────────────────────────────────────────
    "SG": {
        "name":       "Singapore",
        "currency":   "SGD",
        "speed_unit": "kmh",
        "speed_limits": {
            "expressway": {
                "car":           90,
                "bike":          90,
                "heavy_vehicle": 60,
            },
            "urban": {
                "car":           50,
                "bike":          50,
                "heavy_vehicle": 40,
            },
            "school_zone": {
                "car":           40,
                "bike":          40,
                "heavy_vehicle": 40,
            },
        },
        "violations": {
            "over_speeding_1_20": {
                "fine_first":   130,
                "note":         "+4 demerit points.",
            },
            "over_speeding_21_30": {
                "fine_first":   150,
                "note":         "+6 demerit points.",
            },
            "over_speeding_31_40": {
                "fine_first":   170,
                "note":         "+8 demerit points. Court summons.",
            },
            "over_speeding_over40": {
                "fine_first":     0,
                "note":           "Court summons. Possible disqualification.",
            },
            "drunk_driving": {
                "fine_first":   5_000,
                "fine_repeat": 10_000,
                "imprisonment": "Up to 6 months (first); 12 months (repeat)",
                "note":         "BAC > 80mg/100ml blood. Minimum 12-month disqualification.",
            },
            "no_seatbelt": {
                "fine_first":   120,
                "note":         "+3 demerit points. All occupants.",
            },
            "mobile_phone_driving": {
                "fine_first":   200,
                "note":         "+6 demerit points. Court for repeat offenders.",
            },
            "red_light_jumping": {
                "fine_first":   400,
                "note":         "+12 demerit points. Licence suspension.",
            },
            "no_insurance": {
                "fine_first":  1_000,
                "imprisonment": "Up to 3 months",
                "note":         "Motor Vehicles (Third-Party Risks) Act mandatory.",
            },
            "dangerous_driving": {
                "fine_first":  5_000,
                "imprisonment": "Up to 1 year (first offence)",
                "note":         "Reckless or dangerous driving under Road Traffic Act §64.",
            },
            "illegal_racing": {
                "fine_first":  5_000,
                "imprisonment": "Up to 3 years",
                "note":         "Street racing is a criminal offence in Singapore.",
            },
        },
        "documents": [
            "Singapore Driving Licence (Class 2B/2A/2/3/4/5)",
            "Vehicle Registration Card (VRC)",
            "Road Tax (displayed on vehicle)",
            "Motor Insurance Certificate",
        ],
        "emergency": {
            "police":    "999",
            "ambulance": "995",
            "fire":      "995",
            "lta_helpline": "1800-225-5582",
        },
    },

    # ─── Australia ────────────────────────────────────────────────────────────
    "AU": {
        "name":       "Australia",
        "currency":   "AUD",
        "speed_unit": "kmh",
        "speed_limits": {
            "freeway": {
                "car":            110,
                "bike":           110,
                "heavy_vehicle":  100,
            },
            "rural_highway": {
                "car":            100,
                "bike":           100,
                "heavy_vehicle":   90,
            },
            "urban": {
                "car":             50,
                "bike":            50,
                "heavy_vehicle":   50,
            },
            "school_zone": {
                "car":             40,
                "bike":            40,
                "heavy_vehicle":   40,
            },
            "shared_zone": {
                "car":             10,
                "bike":            10,
                "heavy_vehicle":   10,
            },
        },
        "violations": {
            "drunk_driving": {
                "fine_first":    1_100,
                "note":          "BAC ≥ 0.05% (0.02% for P-plate/learner; 0.00% for trucks/buses). Varies by state.",
            },
            "over_speeding_1_10": {
                "fine_first":    263,
                "note":          "NSW: 1–10 km/h over.",
            },
            "over_speeding_11_20": {
                "fine_first":    494,
                "note":          "NSW: 11–20 km/h over. +3 demerit points.",
            },
            "no_seatbelt": {
                "fine_first":    337,
                "note":          "NSW. +3 demerit points. Child restraint: $325.",
            },
            "mobile_phone_driving": {
                "fine_first":    349,
                "note":          "NSW. +5 demerit points (school zone: doubled).",
            },
            "red_light_jumping": {
                "fine_first":    457,
                "note":          "NSW. +3 demerit points.",
            },
        },
        "documents": [
            "Australian Driver Licence (state-issued)",
            "Vehicle Registration Papers",
            "Compulsory Third Party (CTP) Insurance",
        ],
        "emergency": {
            "police":    "000",
            "ambulance": "000",
            "fire":      "000",
            "road_service": "131 111",
        },
    },

    # ─── UAE ──────────────────────────────────────────────────────────────────
    "AE": {
        "name":       "United Arab Emirates",
        "currency":   "AED",
        "speed_unit": "kmh",
        "speed_limits": {
            "highway": {
                "car":           120,
                "bike":          100,
                "heavy_vehicle":  90,
            },
            "urban": {
                "car":            60,
                "bike":           60,
                "heavy_vehicle":  60,
            },
            "school_zone": {
                "car":            40,
                "bike":           40,
                "heavy_vehicle":  40,
            },
        },
        "violations": {
            "drunk_driving": {
                "fine_first":   20_000,
                "imprisonment": "Minimum 1 month; deportation for expats",
                "note":         "Zero tolerance. UAE is predominantly Muslim; alcohol laws strictly enforced.",
            },
            "over_speeding_1_20": {
                "fine_first":     300,
                "note":           "1–20 km/h over limit.",
            },
            "over_speeding_21_30": {
                "fine_first":     600,
                "note":           "21–30 km/h over.",
            },
            "over_speeding_over60": {
                "fine_first":   3_000,
                "note":           "60+ km/h over: vehicle impounded 30 days; 12 black points.",
            },
            "red_light_jumping": {
                "fine_first":   1_000,
                "note":          "+12 black points. Radar-enforced across all emirates.",
            },
            "no_seatbelt": {
                "fine_first":     400,
                "note":          "+4 black points.",
            },
            "mobile_phone_driving": {
                "fine_first":     800,
                "note":          "+4 black points.",
            },
            "dangerous_driving": {
                "fine_first":   2_000,
                "note":          "+23 black points. Vehicle impounded 60 days.",
            },
            "tailgating": {
                "fine_first":     400,
                "note":           "+4 black points. Common on UAE highways.",
            },
        },
        "documents": [
            "UAE Driving Licence",
            "Mulkiya (Vehicle Registration Card)",
            "Motor Insurance Certificate",
            "Wasel (if registered in Abu Dhabi)",
        ],
        "emergency": {
            "police":    "999",
            "ambulance": "998",
            "fire":      "997",
            "rta_dubai": "800-9090",
        },
    },
}

