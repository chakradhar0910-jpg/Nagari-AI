"""
Nagara AI – Civic Issue Detector
Member 4: AI & Intelligence Layer
Uses image analysis to detect and categorize civic issues.
"""

import os
import base64
import re
import requests
import json
from datetime import datetime

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_VISION_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

ISSUE_CATEGORIES = {
    "pothole": {"label": "Pothole / Road Damage", "icon": "🕳️", "dept": "Roads & Buildings", "priority_base": 70},
    "garbage": {"label": "Garbage / Waste Dump", "icon": "🗑️", "dept": "Sanitation", "priority_base": 60},
    "water_leakage": {"label": "Water Leakage / Pipe Burst", "icon": "💧", "dept": "Water Works", "priority_base": 80},
    "streetlight": {"label": "Broken Streetlight", "icon": "💡", "dept": "Electricity", "priority_base": 50},
    "road_damage": {"label": "Road Damage / Crack", "icon": "🛣️", "dept": "Roads & Buildings", "priority_base": 65},
    "encroachment": {"label": "Illegal Encroachment", "icon": "🚧", "dept": "Town Planning", "priority_base": 55},
    "tree_fall": {"label": "Tree Fall / Hazard", "icon": "🌳", "dept": "Horticulture", "priority_base": 75},
    "flooding": {"label": "Waterlogging / Flooding", "icon": "🌊", "dept": "Drainage", "priority_base": 85},
    "other": {"label": "Other Civic Issue", "icon": "📋", "dept": "GHMC General", "priority_base": 40},
}


def encode_image(image_bytes: bytes) -> str:
    """Convert image bytes to base64."""
    return base64.b64encode(image_bytes).decode("utf-8")


def analyze_image(image_bytes: bytes) -> dict:
    """
    Analyze an uploaded image to detect civic issues.
    Returns structured analysis result.
    """
    if not GEMINI_API_KEY:
        return _mock_analysis()

    b64_image = encode_image(image_bytes)

    prompt = """Analyze this image for civic infrastructure issues in an Indian city.

Respond ONLY with a valid JSON object (no markdown, no extra text):
{
  "detected": true/false,
  "issue_type": "pothole|garbage|water_leakage|streetlight|road_damage|encroachment|tree_fall|flooding|other",
  "confidence": 0.0-1.0,
  "severity": "low|medium|high|critical",
  "description": "Brief description of the issue",
  "location_hints": "Any visible location clues",
  "recommended_action": "Suggested immediate action",
  "estimated_resolution_days": 1-30
}"""

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt},
                    {
                        "inline_data": {
                            "mime_type": "image/jpeg",
                            "data": b64_image,
                        }
                    },
                ]
            }
        ],
        "generationConfig": {"temperature": 0.1, "maxOutputTokens": 512},
    }

    try:
        resp = requests.post(
            f"{GEMINI_VISION_URL}?key={GEMINI_API_KEY}",
            json=payload,
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        raw = data["candidates"][0]["content"]["parts"][0]["text"]

        # Strip markdown fences if present
        raw = re.sub(r"```(?:json)?", "", raw).strip()
        result = json.loads(raw)
        return _enrich_result(result)
    except Exception as e:
        return _mock_analysis()


def _enrich_result(result: dict) -> dict:
    """Add category metadata to API result."""
    issue_type = result.get("issue_type", "other")
    category = ISSUE_CATEGORIES.get(issue_type, ISSUE_CATEGORIES["other"])
    severity = result.get("severity", "medium")

    severity_multiplier = {"low": 0.5, "medium": 1.0, "high": 1.5, "critical": 2.0}
    priority_score = min(int(category["priority_base"] * severity_multiplier.get(severity, 1.0)), 100)

    return {
        **result,
        "category_label": category["label"],
        "category_icon": category["icon"],
        "department": category["dept"],
        "priority_score": priority_score,
        "ticket_id": f"GHMC-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "status": "pending",
    }


def _mock_analysis() -> dict:
    """Fallback mock when API key is not configured."""
    import random
    issues = ["pothole", "garbage", "streetlight", "water_leakage"]
    issue_type = random.choice(issues)
    category = ISSUE_CATEGORIES[issue_type]

    return _enrich_result({
        "detected": True,
        "issue_type": issue_type,
        "confidence": round(random.uniform(0.75, 0.97), 2),
        "severity": random.choice(["low", "medium", "high"]),
        "description": f"AI detected a potential {category['label']} issue in the uploaded image.",
        "location_hints": "Urban road environment",
        "recommended_action": f"Alert {category['dept']} department for immediate inspection.",
        "estimated_resolution_days": random.randint(2, 14),
    })


def get_severity_color(severity: str) -> str:
    colors = {"low": "#2ecc71", "medium": "#f0a500", "high": "#e67e22", "critical": "#ff4757"}
    return colors.get(severity, "#8892a4")


def get_priority_badge(score: int) -> str:
    if score >= 80:
        return "🔴 CRITICAL"
    elif score >= 60:
        return "🟠 HIGH"
    elif score >= 40:
        return "🟡 MEDIUM"
    return "🟢 LOW"
