"""
Nagara AI – AI City Assistant (Chatbot)
Member 4: AI & Intelligence Layer
Uses Google Gemini API for intelligent city responses.
"""

import os
import json
import re
import requests
from datetime import datetime

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

SYSTEM_CONTEXT = """
You are Nagara AI, the official AI assistant for Hyderabad Smart City Platform.
You help tourists, citizens, and government authorities with:

TOURISM: Attractions, itineraries, events, best times to visit, local culture, food.
TRAFFIC: Road conditions, congestion zones, alternate routes, travel time estimates.
CIVIC SERVICES: Reporting potholes, garbage, water leakage, streetlights.
EMERGENCY: Nearest hospitals, police stations, fire stations, emergency contacts.
CITY INFO: Weather, local rules, currency, transport options.

Key Hyderabad facts you know:
- Major attractions: Charminar, Golconda Fort, Salar Jung Museum, Hussain Sagar, Ramoji Film City
- Famous food: Hyderabadi Biryani, Haleem, Mirchi ka Salan, Irani Chai, Osmania Biscuits
- Transport: TSRTC buses, Metro Rail (Green, Red, Blue lines), Auto-rickshaws, Ola/Uber
- Emergency: Police 100, Ambulance 108, Fire 101, Women Helpline 1091
- Language: Telugu, Urdu, Hindi, English all widely spoken
- Weather: Best time to visit Oct–March

Be concise, helpful, friendly, and always city-specific. 
Respond in the user's language if possible.
Format responses with emojis for readability.
"""


def call_gemini(prompt: str, history: list = None) -> str:
    """Call Gemini API and return response text."""
    if not GEMINI_API_KEY:
        return _offline_response(prompt)

    messages = []
    if history:
        for msg in history[-6:]:  # last 3 turns
            messages.append({
                "role": msg["role"],
                "parts": [{"text": msg["content"]}],
            })

    messages.append({"role": "user", "parts": [{"text": prompt}]})

    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_CONTEXT}]},
        "contents": messages,
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 1024,
            "topP": 0.9,
        },
    }

    try:
        resp = requests.post(
            f"{GEMINI_URL}?key={GEMINI_API_KEY}",
            json=payload,
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return _offline_response(prompt)


def _offline_response(prompt: str) -> str:
    """Smart rule-based fallback when API key is not set."""
    p = prompt.lower()

    if any(w in p for w in ["itinerary", "plan", "trip", "visit", "day"]):
        return """🗺️ **1-Day Hyderabad Itinerary**

**Morning (9 AM – 12 PM)**
- 🕌 **Charminar** – Start at the iconic monument (45 min)
- 🛍️ **Laad Bazaar** – Browse bangles & pearls nearby
- 🏛️ **Salar Jung Museum** – World-class collection (2 hrs)

**Afternoon (1 PM – 5 PM)**
- 🍛 **Lunch** – Paradise Restaurant / Bawarchi for biryani
- 🏰 **Golconda Fort** – Explore the historic fort (2 hrs)
- ⛲ **Hussain Sagar** – Evening walk by the lake

**Evening (6 PM – 9 PM)**
- 💡 **Golconda Sound & Light Show** – Must-watch (₹130)
- 🍵 **Irani Chai** – At Nimrah Café near Charminar

📌 **Tips:** Start early, carry water, wear comfortable shoes!"""

    if any(w in p for w in ["traffic", "congestion", "road", "route"]):
        return """🚦 **Current Hyderabad Traffic Update**

🔴 **High Congestion:**
- Madhapur / Hitech City (morning rush)
- Secunderabad MG Road (evening)
- Charminar area (always busy)

🟡 **Moderate:**
- Banjara Hills Road No. 12
- Ameerpet junction
- KPHB Colony

🟢 **Clear Routes:**
- Outer Ring Road (ORR) – Best for long distances
- Gachibowli flyover
- Shilparamam road

💡 **Tip:** Use ORR to bypass city traffic. Metro is fastest in peak hours!"""

    if any(w in p for w in ["hospital", "emergency", "ambulance", "doctor", "medical"]):
        return """🚨 **Emergency Services – Hyderabad**

🏥 **Hospitals (24/7):**
- Apollo Hospitals, Jubilee Hills: **040-23607777**
- KIMS Hospital, Secunderabad: **040-44885000**
- Yashoda Hospital, Hitech City: **040-45674567**

👮 **Police:** 100
🚑 **Ambulance:** 108  
🚒 **Fire:** 101
👩 **Women Helpline:** 1091
🧠 **Mental Health:** 1800-599-0019

📍 **Nearest:** Use the Emergency module for GPS navigation to the nearest facility."""

    if any(w in p for w in ["food", "eat", "restaurant", "biryani", "lunch", "dinner"]):
        return """🍛 **Hyderabad Food Guide**

**Must-Try Dishes:**
- 🍚 Hyderabadi Dum Biryani (Paradise, Bawarchi, Shah Ghouse)
- 🍲 Haleem (Pista House – world famous)
- 🌶️ Mirchi ka Salan
- 🥛 Double Ka Meetha (dessert)
- ☕ Irani Chai + Osmania Biscuits

**Top Restaurants:**
- 🏆 **Paradise** – Secunderabad (Biryani HQ)
- 🌟 **Bawarchi** – RTC X Roads
- 💎 **Pista House** – Haleem specialist
- ☕ **Nimrah Café** – Charminar (Irani Chai)
- 🍽️ **Hotel Shadab** – Old City classics

**Food Streets:** Charminar area (evenings), Gachibowli IT hub cafes"""

    if any(w in p for w in ["report", "complaint", "pothole", "garbage", "leak"]):
        return """📋 **How to Report a Civic Issue**

1. Go to **Civic Reporting** in the sidebar
2. Upload a photo of the issue
3. Our AI will automatically detect and categorize it
4. Add your location and description
5. Submit – gets assigned to the right department

**Issue Categories:**
- 🕳️ Potholes & Road Damage
- 🗑️ Garbage / Waste
- 💧 Water Leakage
- 💡 Broken Streetlights
- 🌳 Tree Fall / Other

📞 **GHMC Helpline:** 040-21111111
📱 Or use the app to track your complaint status!"""

    if any(w in p for w in ["weather", "temperature", "rain", "climate"]):
        return """🌤️ **Hyderabad Weather**

**Current Season:** Summer (May–June)
**Temperature:** 35–42°C (hot & humid)

**Best Time to Visit:**
- ❄️ **Oct – Feb**: Pleasant 18–28°C ⭐ Recommended
- 🌸 **Mar – Apr**: Warm, some festivals
- ☔ **Jul – Sep**: Monsoon, heavy rains
- ☀️ **May – Jun**: Very hot, avoid outdoor activity

**Today's Tips:** Carry water, avoid 12–3 PM outdoor visits, use sunscreen."""

    # Generic response
    return """🏙️ **Nagara AI – Smart City Assistant**

I'm here to help with everything about Hyderabad!

Ask me about:
- 🗺️ **Tourism** – Attractions, itineraries, events
- 🚦 **Traffic** – Routes, congestion, metro
- 🍛 **Food** – Restaurants, must-try dishes  
- 🚨 **Emergency** – Hospitals, police, ambulance
- 📋 **Civic Issues** – How to report problems
- 🌤️ **Weather** – Best time to visit

*Configure your Gemini API key in `.env` for AI-powered responses!*"""


def generate_itinerary(preferences: dict) -> str:
    """Generate a customized travel itinerary."""
    days = preferences.get("days", 1)
    interests = preferences.get("interests", ["heritage", "food"])
    budget = preferences.get("budget", "medium")

    prompt = f"""Create a detailed {days}-day Hyderabad travel itinerary for someone interested in {', '.join(interests)}.
Budget level: {budget}. Include:
- Specific timings for each activity
- Entry fees
- Travel tips
- Food recommendations
- Best transport options between places
Format with emojis and clear sections."""

    return call_gemini(prompt)


def analyze_sentiment(text: str) -> dict:
    """Analyze complaint sentiment for priority scoring."""
    urgent_keywords = ["urgent", "emergency", "dangerous", "broken", "flooding", "accident", "severe"]
    score = sum(1 for kw in urgent_keywords if kw in text.lower())
    return {
        "urgency_score": min(score * 30, 100),
        "is_urgent": score >= 2,
    }
