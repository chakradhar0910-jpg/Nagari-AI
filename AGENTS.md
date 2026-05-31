# 🤖 AGENTS.md – Nagara AI Agent Architecture

This document describes all AI agents used in the Nagara AI platform.

---

## Agent 1: City Assistant Agent

**File:** `ai/chatbot.py`  
**Model:** Google Gemini 1.5 Flash  
**Role:** Conversational AI for all city-related queries

### Capabilities
- Tourism guidance & itinerary generation
- Traffic & route information
- Emergency contact provision
- Civic service navigation
- Multilingual support

### System Prompt Context
- Hyderabad geography, culture, transport
- Emergency numbers (Police 100, Ambulance 108, Fire 101)
- Major attractions with timings & fees
- Food recommendations & local culture

### Invocation
```python
from ai.chatbot import call_gemini
response = call_gemini("Plan a 1-day Hyderabad trip", history=[])
```

---

## Agent 2: Civic Vision Agent

**File:** `ai/issue_detector.py`  
**Model:** Google Gemini 1.5 Flash (Vision)  
**Role:** Image analysis for civic infrastructure issues

### Capabilities
- Detect 9 issue categories (pothole, garbage, water_leakage, etc.)
- Assign severity (low / medium / high / critical)
- Calculate priority score (0–100)
- Map to responsible department
- Estimate resolution timeline

### Invocation
```python
from ai.issue_detector import analyze_image
result = analyze_image(image_bytes)
# Returns: {issue_type, severity, confidence, department, priority_score, ...}
```

---

## Agent 3: Itinerary Planner Agent

**File:** `ai/chatbot.py → generate_itinerary()`  
**Model:** Google Gemini 1.5 Flash  
**Role:** Personalized multi-day travel planning

### Input Parameters
- `days`: Trip duration (1–5)
- `interests`: List of interest categories
- `budget`: Budget level (budget/medium/premium)
- `language`: Response language
- `travel_mode`: Preferred transport

### Output
Structured markdown itinerary with:
- Time-wise activity schedule
- Entry fees & timings
- Transport instructions
- Food recommendations
- Local tips

---

## Agent 4: Health Score Engine

**File:** `ai/health_score.py`  
**Type:** Rule-based + live data fusion  
**Role:** City area wellness scoring

### Algorithm
```
health_score = (
    traffic_score    × 0.20 +
    safety_score     × 0.25 +
    cleanliness_score × 0.20 +
    infrastructure   × 0.20 +
    tourist_activity × 0.15
)
```

### Data Sources
- Live complaint counts → cleanliness penalty
- Live traffic congestion → traffic penalty
- Base scores per area (calibrated from GHMC data)
- Random noise for realistic variance

---

## Agent 5: Crowd Prediction Engine

**File:** `ai/health_score.py → get_crowd_prediction()`  
**Type:** Time-series model with weekly patterns  
**Role:** Tourist density forecasting

### Methodology
- 24-hour crowd profiles per attraction
- Weekend multiplier (1.3×)
- Best-time-to-visit recommendation
- Density levels: Empty → Light → Moderate → Crowded → Very Crowded

---

## Offline Mode

When `GEMINI_API_KEY` is not set, all agents fall back to:
- Rule-based keyword matching (chatbot)
- Mock analysis with random realistic values (vision)
- Deterministic predictions (crowd/health)

The platform remains **fully functional** without an API key.

---

## Adding New Agents

1. Create a function in `ai/` directory
2. Add fallback logic for offline mode
3. Register endpoint in `backend/main.py`
4. Connect to UI in relevant `pages/` file
