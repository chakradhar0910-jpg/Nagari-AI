"""
Nagara AI – Analytics & Reporting Engine
Member 5: Maps & Analytics Layer
"""

from database.db_manager import get_complaints, get_traffic_data, get_analytics
from ai.health_score import get_all_health_scores
from datetime import datetime, timedelta
import random


def generate_city_report() -> dict:
    """Generate a comprehensive city performance report."""
    complaints = get_complaints()
    traffic = get_traffic_data()
    health_scores = get_all_health_scores()

    # Complaint statistics
    total = len(complaints)
    resolved = sum(1 for c in complaints if c["status"] == "resolved")
    pending = sum(1 for c in complaints if c["status"] == "pending")
    in_progress = sum(1 for c in complaints if c["status"] == "in_progress")

    category_breakdown = {}
    for c in complaints:
        cat = c.get("category", "other")
        category_breakdown[cat] = category_breakdown.get(cat, 0) + 1

    severity_breakdown = {}
    for c in complaints:
        sev = c.get("severity", "medium")
        severity_breakdown[sev] = severity_breakdown.get(sev, 0) + 1

    # Traffic summary
    avg_congestion = round(sum(t["congestion"] for t in traffic) / len(traffic), 1) if traffic else 0
    avg_speed = round(sum(t["speed"] for t in traffic) / len(traffic), 1) if traffic else 0
    total_incidents = sum(t.get("incidents", 0) for t in traffic)

    # Health summary
    city_health = round(sum(h["total_score"] for h in health_scores) / len(health_scores), 1) if health_scores else 0

    return {
        "report_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "city": "Hyderabad",
        "complaints": {
            "total": total,
            "resolved": resolved,
            "pending": pending,
            "in_progress": in_progress,
            "resolution_rate": round(resolved / total * 100, 1) if total else 0,
            "by_category": category_breakdown,
            "by_severity": severity_breakdown,
        },
        "traffic": {
            "monitored_zones": len(traffic),
            "avg_congestion_pct": avg_congestion,
            "avg_speed_kmh": avg_speed,
            "total_incidents": total_incidents,
            "high_congestion_zones": [t["zone"] for t in traffic if t["congestion"] >= 70],
        },
        "city_health": {
            "overall_score": city_health,
            "grade": "A" if city_health >= 85 else "B" if city_health >= 75 else "C",
            "best_area": max(health_scores, key=lambda x: x["total_score"])["area"] if health_scores else "N/A",
            "needs_attention": [h["area"] for h in health_scores if h["total_score"] < 75],
        },
    }


def get_trend_data(metric: str, days: int = 7) -> list:
    """Get trend data for a metric over N days."""
    data = []
    base = 50
    for i in range(days):
        day = (datetime.now() - timedelta(days=days - 1 - i)).strftime("%b %d")
        value = base + random.randint(-10, 10)
        base = value
        data.append({"date": day, "value": max(0, min(100, value))})
    return data


def get_department_kpis() -> list:
    """KPIs for each municipal department."""
    return [
        {"dept": "Roads & Buildings",  "score": 78, "open": 42, "closed_30d": 187, "sla_met_pct": 82},
        {"dept": "Sanitation",          "score": 65, "open": 28, "closed_30d": 143, "sla_met_pct": 71},
        {"dept": "Water Works",         "score": 82, "open": 15, "closed_30d": 98,  "sla_met_pct": 88},
        {"dept": "Electricity",         "score": 91, "open": 8,  "closed_30d": 212, "sla_met_pct": 95},
        {"dept": "Town Planning",       "score": 70, "open": 19, "closed_30d": 67,  "sla_met_pct": 75},
        {"dept": "Drainage",            "score": 60, "open": 12, "closed_30d": 89,  "sla_met_pct": 68},
        {"dept": "Horticulture",        "score": 85, "open": 6,  "closed_30d": 54,  "sla_met_pct": 90},
        {"dept": "Traffic Management",  "score": 74, "open": 31, "closed_30d": 176, "sla_met_pct": 79},
    ]
