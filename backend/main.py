"""
Nagara AI – FastAPI Backend
Member 2: Backend & APIs
Complete REST API for all platform modules.
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr
from typing import Optional, List
import sys, os, uuid
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from database.db_manager import (
    get_complaints, insert_complaint, update_complaint_status,
    get_tourist_places, get_events, get_traffic_data,
    get_emergency_services, get_analytics, log_chat,
)
from ai.chatbot import call_gemini, generate_itinerary
from ai.issue_detector import analyze_image
from ai.health_score import get_all_health_scores, get_crowd_prediction, get_best_time_to_visit

# ─── App Setup ────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Nagara AI API",
    description="Smart City Intelligence Platform – REST API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Pydantic Models ──────────────────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    history: Optional[List[dict]] = []


class ComplaintRequest(BaseModel):
    category: str
    severity: str = "medium"
    description: str
    location: str
    latitude: float = 17.3850
    longitude: float = 78.4867


class ItineraryRequest(BaseModel):
    days: int = 1
    interests: List[str] = ["heritage", "food"]
    budget: str = "medium"
    language: str = "English"
    travel_mode: str = "Auto + Metro"


class StatusUpdate(BaseModel):
    status: str  # pending | in_progress | resolved


# ─── Root ─────────────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
def root():
    return {
        "platform": "Nagara AI",
        "version": "1.0.0",
        "status": "online",
        "tagline": "One City. One Platform. Infinite Possibilities.",
        "timestamp": datetime.now().isoformat(),
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy", "database": "connected", "ai": "ready"}


# ─── AI Chat ──────────────────────────────────────────────────────────────────
@app.post("/api/v1/chat", tags=["AI"])
def chat(req: ChatRequest):
    session_id = req.session_id or str(uuid.uuid4())[:8]
    response = call_gemini(req.message, history=req.history)
    log_chat(session_id, "user", req.message)
    log_chat(session_id, "assistant", response)
    return {
        "session_id": session_id,
        "response": response,
        "timestamp": datetime.now().isoformat(),
    }


# ─── Tourism ──────────────────────────────────────────────────────────────────
@app.get("/api/v1/tourism/places", tags=["Tourism"])
def get_places(category: Optional[str] = None):
    places = get_tourist_places(category)
    return {"count": len(places), "places": places}


@app.get("/api/v1/tourism/events", tags=["Tourism"])
def get_events_list():
    events = get_events()
    return {"count": len(events), "events": events}


@app.post("/api/v1/tourism/itinerary", tags=["Tourism"])
def create_itinerary(req: ItineraryRequest):
    itinerary = generate_itinerary(req.dict())
    return {
        "days": req.days,
        "itinerary": itinerary,
        "generated_at": datetime.now().isoformat(),
    }


@app.get("/api/v1/tourism/crowd/{place_name}", tags=["Tourism"])
def crowd_prediction(place_name: str):
    predictions = get_crowd_prediction(place_name)
    best_time = get_best_time_to_visit(place_name)
    return {
        "place": place_name,
        "predictions": predictions,
        "best_time": best_time,
    }


# ─── Traffic ──────────────────────────────────────────────────────────────────
@app.get("/api/v1/traffic", tags=["Traffic"])
def traffic():
    data = get_traffic_data()
    high_congestion = [z for z in data if z["congestion"] >= 70]
    return {
        "zones": len(data),
        "high_congestion_zones": len(high_congestion),
        "average_congestion": round(sum(z["congestion"] for z in data) / len(data), 1) if data else 0,
        "data": data,
    }


@app.get("/api/v1/traffic/hotspots", tags=["Traffic"])
def traffic_hotspots():
    data = get_traffic_data()
    hotspots = sorted(data, key=lambda x: -x["congestion"])[:5]
    return {"hotspots": hotspots}


# ─── Civic Complaints ─────────────────────────────────────────────────────────
@app.get("/api/v1/complaints", tags=["Civic"])
def list_complaints(status: Optional[str] = None):
    complaints = get_complaints(status)
    return {"count": len(complaints), "complaints": complaints}


@app.post("/api/v1/complaints", tags=["Civic"], status_code=status.HTTP_201_CREATED)
def create_complaint(req: ComplaintRequest):
    complaint_id = insert_complaint(
        category=req.category,
        severity=req.severity,
        description=req.description,
        location=req.location,
        lat=req.latitude,
        lon=req.longitude,
    )
    ticket_id = f"GHMC-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    return {
        "id": complaint_id,
        "ticket_id": ticket_id,
        "status": "pending",
        "message": "Complaint registered successfully.",
        "created_at": datetime.now().isoformat(),
    }


@app.patch("/api/v1/complaints/{complaint_id}/status", tags=["Civic"])
def update_status(complaint_id: int, update: StatusUpdate):
    valid = ["pending", "in_progress", "resolved"]
    if update.status not in valid:
        raise HTTPException(status_code=400, detail=f"Status must be one of {valid}")
    update_complaint_status(complaint_id, update.status)
    return {"id": complaint_id, "status": update.status, "updated_at": datetime.now().isoformat()}


@app.post("/api/v1/complaints/analyze-image", tags=["Civic"])
async def analyze_civic_image(file: UploadFile = File(...)):
    allowed = ["image/jpeg", "image/png", "image/webp", "image/jpg"]
    if file.content_type not in allowed:
        raise HTTPException(status_code=400, detail="Only JPEG/PNG/WebP images allowed.")
    image_bytes = await file.read()
    result = analyze_image(image_bytes)
    return {"analysis": result, "analyzed_at": datetime.now().isoformat()}


# ─── Emergency ────────────────────────────────────────────────────────────────
@app.get("/api/v1/emergency", tags=["Emergency"])
def emergency_services(type: Optional[str] = None):
    services = get_emergency_services(type)
    return {"count": len(services), "services": services}


@app.get("/api/v1/emergency/nearest", tags=["Emergency"])
def nearest_service(lat: float, lon: float, type: Optional[str] = None):
    import math
    services = get_emergency_services(type)

    def dist(s):
        dlat = math.radians(s["latitude"] - lat)
        dlon = math.radians(s["longitude"] - lon)
        a = math.sin(dlat/2)**2 + math.cos(math.radians(lat)) * math.cos(math.radians(s["latitude"])) * math.sin(dlon/2)**2
        return 6371 * 2 * math.asin(math.sqrt(a))

    for s in services:
        s["distance_km"] = round(dist(s), 2)

    nearest = sorted(services, key=lambda x: x["distance_km"])[:5]
    return {"nearest": nearest, "user_location": {"lat": lat, "lon": lon}}


# ─── Analytics ────────────────────────────────────────────────────────────────
@app.get("/api/v1/analytics/health-scores", tags=["Analytics"])
def health_scores():
    scores = get_all_health_scores()
    city_avg = round(sum(s["total_score"] for s in scores) / len(scores), 1) if scores else 0
    return {
        "city_average": city_avg,
        "areas": scores,
        "timestamp": datetime.now().isoformat(),
    }


@app.get("/api/v1/analytics/metrics", tags=["Analytics"])
def analytics_metrics(metric: str, area: Optional[str] = None, days: int = 30):
    data = get_analytics(metric, area, days)
    return {"metric": metric, "area": area, "days": days, "data": data}


@app.get("/api/v1/analytics/city-summary", tags=["Analytics"])
def city_summary():
    complaints = get_complaints()
    traffic = get_traffic_data()
    scores = get_all_health_scores()
    return {
        "complaints": {
            "total": len(complaints),
            "pending": sum(1 for c in complaints if c["status"] == "pending"),
            "resolved": sum(1 for c in complaints if c["status"] == "resolved"),
            "resolution_rate": round(sum(1 for c in complaints if c["status"] == "resolved") / len(complaints) * 100, 1) if complaints else 0,
        },
        "traffic": {
            "zones": len(traffic),
            "avg_congestion": round(sum(t["congestion"] for t in traffic) / len(traffic), 1) if traffic else 0,
            "high_congestion": sum(1 for t in traffic if t["congestion"] >= 70),
        },
        "city_health": {
            "average_score": round(sum(s["total_score"] for s in scores) / len(scores), 1) if scores else 0,
            "best_area": max(scores, key=lambda x: x["total_score"])["area"] if scores else "N/A",
            "worst_area": min(scores, key=lambda x: x["total_score"])["area"] if scores else "N/A",
        },
        "generated_at": datetime.now().isoformat(),
    }


# ─── Run ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
