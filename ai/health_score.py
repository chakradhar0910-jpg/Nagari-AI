"""
Nagara AI – City Health Score Engine & Crowd Prediction
Member 4: AI & Intelligence Layer
"""

import random
import math
from datetime import datetime, timedelta
from database.db_manager import get_complaints, get_traffic_data


# ─── Health Score Engine ──────────────────────────────────────────────────────
AREA_BASE_SCORES = {
    "Madhapur":      {"traffic": 70, "safety": 85, "cleanliness": 80, "infrastructure": 88, "tourist": 75},
    "Gachibowli":    {"traffic": 75, "safety": 88, "cleanliness": 82, "infrastructure": 90, "tourist": 70},
    "Banjara Hills": {"traffic": 65, "safety": 90, "cleanliness": 88, "infrastructure": 85, "tourist": 80},
    "Jubilee Hills": {"traffic": 70, "safety": 92, "cleanliness": 90, "infrastructure": 87, "tourist": 85},
    "Charminar":     {"traffic": 40, "safety": 72, "cleanliness": 60, "infrastructure": 65, "tourist": 95},
    "Secunderabad":  {"traffic": 55, "safety": 78, "cleanliness": 72, "infrastructure": 75, "tourist": 70},
    "KPHB":          {"traffic": 60, "safety": 80, "cleanliness": 75, "infrastructure": 78, "tourist": 55},
    "Ameerpet":      {"traffic": 50, "safety": 75, "cleanliness": 70, "infrastructure": 72, "tourist": 65},
    "LB Nagar":      {"traffic": 65, "safety": 77, "cleanliness": 73, "infrastructure": 74, "tourist": 50},
    "Film Nagar":    {"traffic": 72, "safety": 85, "cleanliness": 82, "infrastructure": 83, "tourist": 78},
}

WEIGHTS = {
    "traffic":        0.20,
    "safety":         0.25,
    "cleanliness":    0.20,
    "infrastructure": 0.20,
    "tourist":        0.15,
}


def calculate_health_score(area: str) -> dict:
    """Calculate comprehensive health score for an area."""
    base = AREA_BASE_SCORES.get(area, {k: 70 for k in WEIGHTS})

    # Add some live variance
    noise = {k: random.randint(-5, 5) for k in base}
    scores = {k: max(0, min(100, base[k] + noise[k])) for k in base}

    # Fetch live data adjustments
    complaints = get_complaints()
    area_complaints = [c for c in complaints if area.lower() in (c.get("location") or "").lower()]
    pending = sum(1 for c in area_complaints if c["status"] == "pending")
    scores["cleanliness"] = max(0, scores["cleanliness"] - pending * 3)

    traffic_data = get_traffic_data()
    area_traffic = next((t for t in traffic_data if area.lower() in t["zone"].lower()), None)
    if area_traffic:
        congestion_penalty = (area_traffic["congestion"] - 50) / 5
        scores["traffic"] = max(0, scores["traffic"] - max(0, congestion_penalty))

    # Weighted total
    total = sum(scores[k] * WEIGHTS[k] for k in WEIGHTS)
    total = round(total, 1)

    grade = "A+" if total >= 90 else "A" if total >= 85 else "B+" if total >= 80 else "B" if total >= 75 else "C+" if total >= 70 else "C"

    return {
        "area": area,
        "total_score": total,
        "grade": grade,
        "breakdown": scores,
        "trend": random.choice(["+", "+", "+", "-"]),
        "trend_value": random.randint(1, 5),
        "last_updated": datetime.now().strftime("%H:%M"),
    }


def get_all_health_scores() -> list:
    return [calculate_health_score(area) for area in AREA_BASE_SCORES]


# ─── Crowd Prediction System ──────────────────────────────────────────────────
PLACE_CROWD_PROFILES = {
    "Charminar":          [20, 15, 10, 8, 10, 30, 70, 90, 85, 75, 80, 95, 90, 85, 75, 70, 80, 95, 90, 80, 60, 40, 30, 25],
    "Golconda Fort":      [5,  5,  5,  5,  5,  10, 40, 75, 80, 70, 65, 60, 65, 70, 75, 80, 70, 85, 90, 60, 30, 15, 8,  5],
    "Hussain Sagar":      [10, 5,  5,  5,  5,  15, 30, 55, 60, 55, 50, 60, 65, 55, 50, 65, 80, 95, 90, 85, 75, 60, 40, 20],
    "Salar Jung Museum":  [0,  0,  0,  0,  0,  0,  20, 55, 70, 75, 80, 85, 75, 70, 75, 80, 70, 50, 30, 15, 5,  0,  0,  0],
    "Ramoji Film City":   [0,  0,  0,  0,  0,  0,  10, 50, 80, 85, 90, 85, 80, 85, 90, 85, 70, 40, 15, 5,  0,  0,  0,  0],
    "Birla Mandir":       [5,  5,  5,  5,  5,  15, 60, 75, 70, 55, 50, 60, 70, 60, 50, 60, 70, 85, 90, 80, 60, 40, 30, 15],
}


def get_crowd_prediction(place: str, hours: int = 24) -> list:
    """Return hourly crowd density predictions."""
    profile = PLACE_CROWD_PROFILES.get(place, [50] * 24)
    current_hour = datetime.now().hour
    predictions = []

    for i in range(hours):
        hour = (current_hour + i) % 24
        base = profile[hour]
        # Add realistic noise
        noise = random.randint(-8, 8)
        density = max(0, min(100, base + noise))

        # Day-of-week factor
        day = (datetime.now() + timedelta(hours=i)).weekday()
        if day >= 5:  # Weekend
            density = min(100, int(density * 1.3))

        predictions.append({
            "hour": hour,
            "hour_label": f"{hour:02d}:00",
            "density": density,
            "level": _crowd_level(density),
            "color": _crowd_color(density),
            "timestamp": (datetime.now() + timedelta(hours=i)).strftime("%Y-%m-%d %H:%M"),
        })

    return predictions


def get_best_time_to_visit(place: str) -> dict:
    """Return the best time window to visit a place."""
    profile = PLACE_CROWD_PROFILES.get(place, [50] * 24)
    min_crowd = min(profile)
    best_hours = [h for h, c in enumerate(profile) if c == min_crowd or c <= min_crowd + 10]
    best_hours = [h for h in best_hours if 7 <= h <= 20]  # daylight hours

    if not best_hours:
        best_hours = [9]

    best_hour = best_hours[0]
    return {
        "best_hour": best_hour,
        "best_time": f"{best_hour:02d}:00 – {best_hour+2:02d}:00",
        "expected_crowd": profile[best_hour],
        "recommendation": _crowd_advice(profile[best_hour]),
    }


def _crowd_level(density: int) -> str:
    if density >= 80:  return "Very Crowded"
    if density >= 60:  return "Crowded"
    if density >= 40:  return "Moderate"
    if density >= 20:  return "Light"
    return "Empty"


def _crowd_color(density: int) -> str:
    if density >= 80:  return "#ff4757"
    if density >= 60:  return "#e67e22"
    if density >= 40:  return "#f0a500"
    if density >= 20:  return "#00d4aa"
    return "#2ecc71"


def _crowd_advice(density: int) -> str:
    if density >= 80:  return "⚠️ Very crowded — consider a different time."
    if density >= 60:  return "🟠 Busy — expect queues and crowds."
    if density >= 40:  return "🟡 Moderate — manageable crowds."
    if density >= 20:  return "🟢 Light — great time to visit!"
    return "✅ Almost empty — perfect for peaceful exploration!"
