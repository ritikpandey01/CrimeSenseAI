"""
CrimeSenseAI — NLP Parser Service
Rule-based NLP engine for extracting structured entities from raw FIR text.
Extracts: Crime Type, Location, Date/Time, Suspect Description, Weapon/Vehicle.
Each field gets a confidence score (0.0 - 1.0).
"""

import re
from datetime import datetime, timedelta

# ─────────────────────────────────────────────
# Crime Type Dictionary with keywords & severity
# ─────────────────────────────────────────────

CRIME_TYPES = {
    "HOMICIDE": {
        "keywords": ["murder", "homicide", "killed", "killing", "death", "dead body", "fatal", "shot dead", "stabbed to death"],
        "severity": 1.0,
    },
    "ROBBERY": {
        "keywords": ["robbery", "robbed", "loot", "looted", "looting", "snatching", "snatched", "held up", "holdup", "mugged", "mugging", "dacoity", "dacoit"],
        "severity": 0.85,
    },
    "ASSAULT": {
        "keywords": ["assault", "assaulted", "attacked", "beat", "beaten", "beating", "hit", "punched", "punching", "slapped", "physical violence"],
        "severity": 0.80,
    },
    "BATTERY": {
        "keywords": ["battery", "domestic battery", "physical harm", "bodily harm", "injured", "domestic violence"],
        "severity": 0.75,
    },
    "SEXUAL ASSAULT": {
        "keywords": ["rape", "raped", "sexual assault", "molestation", "molested", "sexual harassment", "indecent", "sexual abuse"],
        "severity": 0.95,
    },
    "KIDNAPPING": {
        "keywords": ["kidnap", "kidnapped", "kidnapping", "abducted", "abduction", "missing person", "hostage", "ransom"],
        "severity": 0.93,
    },
    "THEFT": {
        "keywords": ["theft", "stolen", "stole", "steal", "stealing", "pickpocket", "shoplifting", "pilferage", "chain snatching"],
        "severity": 0.50,
    },
    "BURGLARY": {
        "keywords": ["burglary", "break-in", "broke into", "breaking and entering", "house break", "trespassed", "forced entry"],
        "severity": 0.65,
    },
    "MOTOR VEHICLE THEFT": {
        "keywords": ["car stolen", "vehicle stolen", "car theft", "bike stolen", "motorcycle stolen", "auto theft", "carjacking", "carjacked"],
        "severity": 0.60,
    },
    "ARSON": {
        "keywords": ["arson", "set fire", "fire set", "burned", "burning", "fire", "set ablaze", "torched"],
        "severity": 0.90,
    },
    "NARCOTICS": {
        "keywords": ["drugs", "narcotics", "cocaine", "heroin", "marijuana", "ganja", "meth", "drug dealer", "drug trafficking", "substance"],
        "severity": 0.45,
    },
    "WEAPONS VIOLATION": {
        "keywords": ["weapon", "gun", "firearm", "pistol", "revolver", "rifle", "knife", "blade", "armed", "illegal weapon", "ammunition"],
        "severity": 0.75,
    },
    "FRAUD": {
        "keywords": ["fraud", "scam", "cheat", "cheated", "deceived", "forgery", "forged", "embezzlement", "ponzi", "fake"],
        "severity": 0.35,
    },
    "VANDALISM": {
        "keywords": ["vandalism", "vandalized", "damaged", "property damage", "graffiti", "broken window", "smashed", "destroyed"],
        "severity": 0.30,
    },
    "CRIMINAL TRESPASS": {
        "keywords": ["trespass", "trespassing", "unauthorized entry", "illegal entry", "encroachment"],
        "severity": 0.25,
    },
    "STALKING": {
        "keywords": ["stalking", "stalked", "following", "followed repeatedly", "harassment", "harrassing", "threatening"],
        "severity": 0.55,
    },
    "DOMESTIC VIOLENCE": {
        "keywords": ["domestic violence", "domestic abuse", "husband beat", "wife beat", "spouse", "family violence"],
        "severity": 0.70,
    },
}

# ─────────────────────────────────────────────
# Location Patterns
# ─────────────────────────────────────────────

LOCATION_PATTERNS = [
    # Street addresses: "123 Main Street", "45XX W Chicago Ave"
    r'\b\d{1,5}(?:XX)?\s+(?:[NSEW]\s+)?[A-Z][a-zA-Z]+(?:\s+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Boulevard|Blvd|Lane|Ln|Way|Place|Pl|Court|Ct|Circle|Cir|Highway|Hwy))\b',
    # "near/at/on <Location>"
    r'(?:near|at|on|outside|in front of|behind|beside|opposite)\s+([A-Z][a-zA-Z\s]+(?:Station|Park|Mall|Market|School|College|Hospital|Temple|Mosque|Church|Chowk|Nagar|Colony|Society|Complex|Building|Tower|Bridge|Crossing|Junction|Square|Gate))',
    # Area/locality names with suffixes
    r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Nagar|Colony|Society|Complex|Chowk|Market|Area|Sector|Block|Phase|Ward|Division|District|Zone|Road|Street|Avenue|Marg|Path|Lane)\b',
    # "in <Area>" pattern
    r'(?:in|at|from)\s+([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+){0,3})',
]

# ─────────────────────────────────────────────
# Date/Time Patterns
# ─────────────────────────────────────────────

DATE_PATTERNS = [
    # MM/DD/YYYY
    (r'\b(\d{1,2}/\d{1,2}/\d{2,4})\b', "%m/%d/%Y"),
    # DD-MM-YYYY
    (r'\b(\d{1,2}-\d{1,2}-\d{2,4})\b', "%d-%m-%Y"),
    # Month DD, YYYY
    (r'\b((?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4})\b', None),
    # DD Month YYYY
    (r'\b(\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4})\b', None),
]

TIME_PATTERNS = [
    # 12-hour format: "10:30 PM", "2:15 am"
    r'\b(\d{1,2}:\d{2}\s*(?:AM|PM|am|pm|a\.m\.|p\.m\.))\b',
    # 24-hour format: "22:30", "14:15"
    r'\b(\d{1,2}:\d{2})\s*(?:hrs?|hours?)?\b',
    # Relative time words
    r'\b(morning|afternoon|evening|night|midnight|dawn|dusk|early morning|late night|early hours)\b',
]

# ─────────────────────────────────────────────
# Suspect Description Patterns
# ─────────────────────────────────────────────

SUSPECT_PATTERNS = {
    "age": [
        r'\b(\d{1,2})\s*(?:year|yr)s?\s*old\b',
        r'\bage(?:d)?\s*(\d{1,2})\b',
        r'\b(young|middle[- ]aged|elderly|teenage|adolescent)\b',
    ],
    "gender": [
        r'\b(male|female|man|woman|boy|girl|gentleman|lady)\b',
    ],
    "physical": [
        r'\b(tall|short|medium build|heavy set|slim|thin|muscular|fat|dark complexion|fair complexion|dark skin|light skin|bald|beard|mustache|moustache|tattoo|scar)\b',
    ],
    "clothing": [
        r'(?:wearing|wore|dressed in|clad in)\s+([a-zA-Z\s]+?)(?:\.|,|and|with)',
        r'\b(black jacket|red shirt|blue jeans|hoodie|mask|helmet|cap|hat)\b',
    ],
    "vehicle": [
        r'\b(?:driving|rode|riding|in a|on a)\s+(black|white|red|blue|grey|gray|silver|green)?\s*(car|truck|van|motorcycle|bike|scooter|auto|SUV|sedan|hatchback)\b',
        r'\b(car|truck|van|motorcycle|bike|scooter|auto|SUV)\s+(?:number|plate|registration)\s*(?:number)?[\s:]*([A-Z]{2}[\s-]?\d{1,2}[\s-]?[A-Z]{1,3}[\s-]?\d{1,4})\b',
    ],
    "weapon": [
        r'\b(gun|pistol|revolver|rifle|knife|blade|sword|machete|bat|iron rod|stick|hammer|acid|bomb|explosive)\b',
    ],
}


def parse_fir(text: str) -> dict:
    """
    Parse raw FIR text and extract structured entities.
    Returns extracted fields with confidence scores and explanation.
    """
    text_lower = text.lower()
    result = {
        "crime_type": None,
        "crime_type_confidence": 0.0,
        "location": None,
        "location_confidence": 0.0,
        "date": None,
        "date_confidence": 0.0,
        "time": None,
        "time_confidence": 0.0,
        "suspect_details": {},
        "suspect_confidence": 0.0,
        "risk_score": 0.0,
        "risk_level": "Low",
        "explanation": [],
        "extracted_entities": [],
    }

    # ── 1. Crime Type Detection ──
    best_crime = None
    best_score = 0
    matched_keywords = []

    for crime, info in CRIME_TYPES.items():
        matches = [kw for kw in info["keywords"] if kw in text_lower]
        if matches:
            score = len(matches) / len(info["keywords"])
            # Boost score for exact multi-word matches
            if any(len(kw.split()) > 1 for kw in matches):
                score = min(score + 0.2, 1.0)
            # Strong boost if the crime category name itself appears in text
            # e.g., "robbery" in text → ROBBERY gets a major boost
            crime_name_lower = crime.lower()
            if crime_name_lower in text_lower or any(
                kw == crime_name_lower for kw in matches
            ):
                score = min(score + 0.5, 1.0)
            if score > best_score:
                best_score = score
                best_crime = crime
                matched_keywords = matches

    if best_crime:
        confidence = min(0.5 + best_score * 0.5, 0.98)
        result["crime_type"] = best_crime
        result["crime_type_confidence"] = round(confidence, 2)
        result["extracted_entities"].append({
            "field": "Crime Type",
            "value": best_crime,
            "confidence": round(confidence, 2),
            "matched_keywords": matched_keywords,
        })
        result["explanation"].append(
            f"Detected crime type '{best_crime}' based on keyword matches: {', '.join(matched_keywords)}"
        )

    # ── 2. Location Extraction ──
    # Collect locations with priority levels (lower = better)
    address_locations = []  # Street addresses — highest priority
    landmark_locations = []  # Near landmarks
    generic_locations = []  # Generic "in/at" matches

    # Pattern 0: Street addresses (highest priority)
    addr_matches = re.findall(LOCATION_PATTERNS[0], text, re.IGNORECASE)
    address_locations.extend(addr_matches)

    # Pattern 1: Near landmarks
    lm_matches = re.findall(LOCATION_PATTERNS[1], text, re.IGNORECASE)
    landmark_locations.extend(lm_matches)

    # Pattern 2: Area names with suffixes
    area_matches = re.findall(LOCATION_PATTERNS[2], text, re.IGNORECASE)
    landmark_locations.extend(area_matches)

    # Pattern 3: Generic "in/at" — lowest priority
    gen_matches = re.findall(LOCATION_PATTERNS[3], text, re.IGNORECASE)
    generic_locations.extend(gen_matches)

    # Pick best location: prefer address > landmark > generic
    all_locations = address_locations + landmark_locations + generic_locations
    all_locations = list(dict.fromkeys([loc.strip() for loc in all_locations if len(loc.strip()) > 3]))

    # Filter out obviously bad matches (common words, partial sentences)
    stop_phrases = {"the", "approximately", "two", "one", "this", "that", "they"}
    all_locations = [loc for loc in all_locations if loc.lower() not in stop_phrases]

    if all_locations:
        # Prefer address_locations first
        if address_locations:
            location = address_locations[0].strip()
        elif landmark_locations:
            location = landmark_locations[0].strip()
        else:
            location = all_locations[0]

        confidence = min(0.6 + 0.1 * len(all_locations), 0.95)
        result["location"] = location
        result["location_confidence"] = round(confidence, 2)
        result["extracted_entities"].append({
            "field": "Location",
            "value": location,
            "confidence": round(confidence, 2),
            "all_locations": all_locations[:5],
        })
        result["explanation"].append(
            f"Identified location '{location}' from address pattern matching"
        )

    # ── 3. Date Extraction ──
    date_found = None
    for pattern, fmt in DATE_PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            date_found = match.group(1)
            break

    # Check relative dates
    if not date_found:
        today = datetime.now()
        relative_map = {
            "today": today.strftime("%m/%d/%Y"),
            "yesterday": (today - timedelta(days=1)).strftime("%m/%d/%Y"),
            "last night": (today - timedelta(days=1)).strftime("%m/%d/%Y"),
            "this morning": today.strftime("%m/%d/%Y"),
            "last week": (today - timedelta(weeks=1)).strftime("%m/%d/%Y"),
        }
        for phrase, date_val in relative_map.items():
            if phrase in text_lower:
                date_found = f"{date_val} ({phrase})"
                break

    if date_found:
        result["date"] = date_found
        result["date_confidence"] = 0.85
        result["extracted_entities"].append({
            "field": "Date",
            "value": date_found,
            "confidence": 0.85,
        })
        result["explanation"].append(f"Extracted date: {date_found}")

    # ── 4. Time Extraction ──
    time_found = None
    for pattern in TIME_PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            time_found = match.group(1)
            break

    if time_found:
        result["time"] = time_found
        result["time_confidence"] = 0.80
        result["extracted_entities"].append({
            "field": "Time",
            "value": time_found,
            "confidence": 0.80,
        })
        result["explanation"].append(f"Extracted time: {time_found}")

    # ── 5. Suspect Description ──
    suspect = {}
    suspect_matches = 0

    for category, patterns in SUSPECT_PATTERNS.items():
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                if isinstance(matches[0], tuple):
                    value = " ".join([m for m in matches[0] if m]).strip()
                else:
                    value = matches[0].strip()
                if value:
                    if category in suspect:
                        suspect[category] = suspect[category] + ", " + value
                    else:
                        suspect[category] = value
                    suspect_matches += 1

    if suspect:
        confidence = min(0.4 + suspect_matches * 0.1, 0.90)
        result["suspect_details"] = suspect
        result["suspect_confidence"] = round(confidence, 2)
        result["extracted_entities"].append({
            "field": "Suspect Details",
            "value": suspect,
            "confidence": round(confidence, 2),
        })

        details = [f"{k}: {v}" for k, v in suspect.items()]
        result["explanation"].append(
            f"Extracted suspect description — {'; '.join(details)}"
        )

    # ── 6. Risk Score Computation ──
    risk = 0.3  # base risk
    if best_crime:
        risk = CRIME_TYPES[best_crime]["severity"]

    # Time-of-day factor
    if time_found:
        time_lower = time_found.lower()
        if any(w in time_lower for w in ["night", "midnight", "pm", "late", "dawn", "early hours"]):
            risk = min(risk + 0.05, 1.0)

    # Weapon presence
    if "weapon" in suspect:
        risk = min(risk + 0.10, 1.0)

    risk = round(risk, 2)
    result["risk_score"] = risk

    if risk >= 0.75:
        result["risk_level"] = "Critical"
    elif risk >= 0.50:
        result["risk_level"] = "High"
    elif risk >= 0.25:
        result["risk_level"] = "Medium"
    else:
        result["risk_level"] = "Low"

    result["explanation"].append(
        f"Computed risk score: {risk} ({result['risk_level']}) — "
        f"based on crime severity"
        + (" + nighttime factor" if time_found and any(w in time_found.lower() for w in ["night", "pm", "late"]) else "")
        + (" + weapon presence" if "weapon" in suspect else "")
    )

    return result


# ─────────────────────────────────────────────
# Sample FIR texts for demo
# ─────────────────────────────────────────────

SAMPLE_FIRS = [
    {
        "title": "Armed Robbery Report",
        "text": "On 03/15/2024 at approximately 10:30 PM, a robbery occurred at 245 W Chicago Avenue near the Shell gas station. Two male suspects, aged approximately 25-30 years old, wearing black hoodies and masks, approached the victim at gunpoint. The suspects demanded cash and the victim's mobile phone. One suspect was tall with a dark complexion and had a tattoo on his right arm. They fled in a black sedan heading south on Michigan Avenue. The victim sustained minor injuries during the altercation."
    },
    {
        "title": "Residential Burglary",
        "text": "Yesterday morning, a burglary was reported at 1820 N Sawyer Avenue in Humboldt Park area. The homeowner returned from work to find the back door forced open. Electronics including a laptop, TV, and jewelry box were stolen. Neighbors reported seeing a white van parked outside the residence around 2:00 PM. A young male wearing blue jeans and a grey hoodie was seen carrying items into the van. The estimated loss is approximately $5,000."
    },
    {
        "title": "Street Assault Incident",
        "text": "This morning at 7:45 AM, an assault took place near Garfield Park on West Madison Street. The victim, a 35-year-old woman, was attacked by an unknown male suspect while walking to the bus stop. The suspect punched the victim multiple times and stole her purse containing cash and credit cards. The suspect is described as a middle-aged man, approximately 5'10, heavy set, with a beard, wearing a red shirt and dark pants. He fled on foot towards the west side."
    },
    {
        "title": "Drug Activity Report",
        "text": "On January 12, 2024, officers received a tip about narcotics activity at 3500 S State Street in Bronzeville. Surveillance confirmed multiple drug transactions occurring between 6:00 PM and midnight. The primary suspect is a male in his early 30s, slim build, frequently seen driving a silver SUV with tinted windows. Multiple bags of suspected cocaine and marijuana were observed during the transactions. The area has had 12 similar reports in the last 3 months."
    },
]
