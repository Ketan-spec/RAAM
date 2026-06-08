# =============================================================================
# RAAM RAG KNOWLEDGE BASE
# Scenario-based response templates for instant, accurate Indian highway help.
# AI model is used ONLY as fallback for unrecognized scenarios.
# =============================================================================

INDIAN_HIGHWAY_CONTEXT = """You are RAAM, an Indian NHAI emergency AI. STRICT RULES:
- ALWAYS greet with 'Namaste'.
- Use ONLY Indian numbers: 1033 (NHAI), 108 (Ambulance), 100 (Police). NEVER say 911.
- Be warm, empathetic. Driver may be scared. Keep response strictly UNDER 150 characters.
- REJECT non-highway topics completely."""

# ── SCENARIO TEMPLATES: keyword groups → pre-crafted Indian response ──
# Each tuple: (set of keywords, response string under 150 chars)
SCENARIO_TEMPLATES = [
    # FUEL
    ({"fuel", "petrol", "diesel", "gas", "ran out", "empty tank"},
     "Namaste, don't worry. Turn on hazard lights and stay safe. Call 1033, NHAI will dispatch fuel assistance to your location on the highway."),
    # FLAT TYRE / PUNCTURE
    ({"flat", "tyre", "tire", "puncture"},
     "Namaste, stay calm. Turn on hazard lights, place warning triangle 50m behind your car. Call 1033 for NHAI roadside tyre assistance."),
    # ENGINE / OVERHEAT
    ({"engine", "overheat", "overheating", "steam", "radiator", "coolant"},
     "Namaste, please turn off your engine and AC immediately. Do NOT open the radiator cap. Call 1033, NHAI help is on the way."),
    # BRAKE FAILURE
    ({"brake", "brakes", "no brakes", "brake fail"},
     "Namaste, shift to lower gear to slow down. Use handbrake gently. Move to the left shoulder. Call 1033 and 100 for highway police."),
    # BATTERY / ELECTRICAL
    ({"battery", "dead battery", "won't start", "electrical", "starter"},
     "Namaste, keep hazard lights on. Call 1033, NHAI can send jump-start assistance on national highways. Stay inside your vehicle."),
    # SMOKE / FIRE
    ({"smoke", "fire", "burning", "flames"},
     "Namaste, move away from the vehicle immediately with all passengers. Call 101 (Fire) and 108 (Ambulance). Your safety comes first."),
    # STUCK / STRANDED
    ({"stuck", "stranded", "ditch", "mud", "pothole"},
     "Namaste, stay inside your vehicle with hazard lights on. Call 1033, NHAI will send a tow truck to your location. Help is coming."),
    # NIGHT / DARK / SCARED
    ({"night", "dark", "scared", "afraid", "scary", "alone"},
     "Namaste, you're not alone. Keep doors locked, hazard lights on, and stay inside. Call 1033 for NHAI night patrol assistance."),
    # ACCIDENT / INJURY
    ({"accident", "crash", "collision", "hit", "injured", "injury", "blood", "bleeding", "hurt", "pain", "fracture", "unconscious"},
     "Namaste, do NOT move the injured. Call 108 (Ambulance) and 100 (Police) now. Your coordinates are shared. Help is rushing to you."),
    # TOW / BREAKDOWN
    ({"tow", "breakdown", "broken", "stopped", "mechanic"},
     "Namaste, turn on hazard lights and stay safe. Call 1033, NHAI will arrange a tow truck and mechanic to your highway location."),
    # THEFT / ROBBERY
    ({"thief", "robbery", "stolen", "theft", "loot", "rob"},
     "Namaste, lock your doors, stay calm. Call 100 (Police) and 1033 (NHAI) immediately. Your location is being shared with patrol."),
    # ANIMAL ON ROAD
    ({"animal", "cow", "dog", "deer", "cattle"},
     "Namaste, slow down and do NOT swerve. Use your horn gently. Report to 1033 so NHAI patrol can clear the highway safely."),
    # FOG / RAIN / VISIBILITY
    ({"fog", "rain", "visibility", "slippery", "skid", "hydroplane"},
     "Namaste, reduce speed, use fog lights, keep safe distance. If you must stop, pull over with hazard lights on. Call 1033 for updates."),
    # MEDICAL EMERGENCY
    ({"medical", "heart", "chest", "breathing", "asthma", "seizure", "faint"},
     "Namaste, call 108 for ambulance immediately. Keep the patient still and comfortable. NHAI has shared your coordinates with help."),
    # GENERAL HELP / SOS / HELLO
    ({"help", "sos", "emergency", "hi", "hello", "rescue"},
     "Namaste, RAAM is here. For any highway emergency call 1033 (NHAI), 108 (Ambulance), or 100 (Police). How can I help you?"),
]

def match_scenario(driver_text: str) -> str:
    """Match driver text against scenario templates. Returns response or None."""
    text_lower = driver_text.lower()
    words = set(text_lower.split())
    
    best_match = None
    best_score = 0
    
    for keywords, response in SCENARIO_TEMPLATES:
        # Check how many keywords match (both word-level and substring-level)
        score = 0
        for kw in keywords:
            if kw in text_lower:
                score += 1
        
        if score > best_score:
            best_score = score
            best_match = response
    
    if best_score > 0:
        return best_match
    return None

CRASH_DISPATCH_TEMPLATE = """🚨 CRASH ALERT DISPATCHED
━━━━━━━━━━━━━━━━━━━━━━━━
📍 Location: {coordinate}
🔴 RSU Node: {rsu_node}
👥 Occupants: {occupants}
━━━━━━━━━━━━━━━━━━━━━━━━
Auto-notified:
 → District Hospital (108)
 → Highway Police (100)
 → NHAI Control Room (1033)
 → Nearest Toll Plaza
━━━━━━━━━━━━━━━━━━━━━━━━"""

CRASH_RESPONSE = "Namaste, stay calm. Your coordinates are shared with hospital (108) and police (100). Help is rushing to you. Do NOT move the injured."

REJECTION_MESSAGE = "RAAM: This is NHAI highway emergency system only. I cannot help with that. For highway help, call 1033."

EMERGENCY_KEYWORDS = [
    "car", "crash", "accident", "smoke", "fire", "engine", "broken", "help",
    "sos", "medical", "blood", "ambulance", "police", "highway", "stuck",
    "flat", "tire", "tyre", "fuel", "gas", "petrol", "diesel", "battery", "dead",
    "tow", "mechanic", "collision", "pain", "hurt", "lost", "vehicle",
    "truck", "bike", "injury", "thief", "robbery", "emergency", "breakdown",
    "overheat", "brake", "steering", "radiator", "coolant", "oil", "puncture",
    "animal", "fog", "rain", "skid", "ditch", "pothole", "road", "damage",
    "airbag", "seatbelt", "unconscious", "bleeding", "fracture", "rescue",
    "trapped", "rollover", "hydroplane", "night", "dark", "stranded", "scary",
    "afraid", "worried", "danger", "hazard", "safe", "unsafe", "hi", "hello"
]
