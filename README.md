# 🏙️ Nagara AI – Smart City Intelligence & Tourism Platform

> **"One City. One Platform. Infinite Possibilities."**

Nagara AI is a production-ready, AI-powered Smart City Operating System that connects **citizens**, **tourists**, and **government authorities** through a unified intelligent platform — built for Hyderabad, scalable to any city.

---

## 📸 Platform Overview

| Module | Description |
|--------|-------------|
| 🧳 **Smart Tourism** | AI itinerary generation, crowd predictions, attraction discovery |
| 🚦 **Traffic Intelligence** | Live congestion monitoring, route optimization, incident alerts |
| 📸 **Civic Issue Reporting** | AI image detection for potholes, garbage, water leaks |
| 🚨 **Emergency Response** | Nearest hospitals, police & fire stations with GPS navigation |
| 🤖 **AI City Assistant** | Conversational AI powered by Gemini for all city queries |
| 📊 **Government Dashboard** | Analytics, heatmaps, city health scores, AI insights |

---

## 🚀 Quick Start (5 Minutes)

### 1. Clone & Install

```bash
git clone https://github.com/your-repo/Nagara-AI.git
cd Nagara-AI
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

Get your free Gemini API key at: https://makersuite.google.com/app/apikey

### 3. Launch the Platform

```bash
# Start Streamlit Frontend (Primary)
streamlit run app.py

# Optional: Start FastAPI Backend (separate terminal)
cd backend
uvicorn main:app --reload --port 8000
```

### 4. Open in Browser

- **Frontend:** http://localhost:8501
- **API Docs:** http://localhost:8000/docs

---

## 📁 Project Structure

```
Nagara-AI/
├── app.py                      # 🏠 Main Streamlit entry point
├── requirements.txt            # 📦 Python dependencies
├── .env.example                # ⚙️ Environment config template
├── .streamlit/
│   └── config.toml             # 🎨 Streamlit dark theme config
│
├── pages/                      # 📄 Streamlit multi-page modules
│   ├── Tourism.py              # 🧳 Smart Tourism Assistant
│   ├── Traffic.py              # 🚦 Traffic Intelligence
│   ├── Civic_Reporting.py      # 📸 Civic Issue Detection
│   ├── Emergency.py            # 🚨 Emergency Response
│   ├── AI_Assistant.py         # 🤖 AI City Chatbot
│   └── Government_Dashboard.py # 📊 Gov Analytics Dashboard
│
├── database/
│   ├── __init__.py
│   ├── db_manager.py           # 🗄️ SQLite CRUD & schema
│   └── nagara.db               # 💾 Auto-created SQLite DB
│
├── ai/
│   ├── __init__.py
│   ├── chatbot.py              # 🤖 Gemini AI integration
│   ├── issue_detector.py       # 👁️ Vision AI for civic issues
│   └── health_score.py         # 📊 City health & crowd prediction
│
├── maps/
│   ├── __init__.py
│   └── city_maps.py            # 🗺️ Folium interactive maps
│
├── backend/
│   ├── __init__.py
│   └── main.py                 # ⚡ FastAPI REST API
│
├── analytics/
│   ├── __init__.py
│   └── dashboard.py            # 📈 Analytics & reporting engine
│
└── utils/
    ├── __init__.py
    └── session_manager.py      # 🔐 Streamlit session management
```

---

## 👥 Team Structure & Contributions

| Member | Role | Responsibilities | Files |
|--------|------|-----------------|-------|
| **Member 1** | Frontend & UI | Home, all page layouts, navigation, components | `app.py`, `pages/*.py` |
| **Member 2** | Backend & APIs | FastAPI, REST endpoints, auth, integration | `backend/main.py` |
| **Member 3** | Database Layer | Schema, CRUD, seed data, query optimization | `database/db_manager.py` |
| **Member 4** | AI & Intelligence | Gemini, vision AI, health scores, crowd prediction | `ai/*.py` |
| **Member 5** | Maps & Analytics | Folium maps, heatmaps, reporting, government dashboard | `maps/`, `analytics/` |

---

## 🔌 API Reference

### Base URL: `http://localhost:8000`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Platform info & health |
| POST | `/api/v1/chat` | AI city assistant chat |
| GET | `/api/v1/tourism/places` | List tourist attractions |
| GET | `/api/v1/tourism/events` | Upcoming events |
| POST | `/api/v1/tourism/itinerary` | Generate AI itinerary |
| GET | `/api/v1/tourism/crowd/{place}` | Crowd predictions |
| GET | `/api/v1/traffic` | Live traffic data |
| GET | `/api/v1/traffic/hotspots` | Top congested zones |
| GET | `/api/v1/complaints` | List civic complaints |
| POST | `/api/v1/complaints` | Submit new complaint |
| POST | `/api/v1/complaints/analyze-image` | AI image analysis |
| PATCH | `/api/v1/complaints/{id}/status` | Update complaint status |
| GET | `/api/v1/emergency` | Emergency services |
| GET | `/api/v1/emergency/nearest` | Nearest service by GPS |
| GET | `/api/v1/analytics/health-scores` | Area health scores |
| GET | `/api/v1/analytics/city-summary` | City-wide KPIs |

Full interactive docs: http://localhost:8000/docs

---

## 🗄️ Database Schema

### Tables

- **`users`** – Platform users (tourists, citizens, govt)
- **`complaints`** – Civic issue reports with AI analysis
- **`tourist_places`** – 12+ Hyderabad attractions with metadata
- **`traffic_data`** – Real-time zone congestion & speed
- **`emergency_services`** – 12+ hospitals, police, fire stations
- **`events`** – City events & festivals
- **`analytics_data`** – Time-series city metrics (30-day seed)
- **`chat_logs`** – AI assistant conversation history

---

## 🤖 AI Features

### Gemini Integration
- **Chat**: Contextual city assistant with conversation history
- **Itinerary Generation**: Custom multi-day travel plans
- **Vision AI**: Civic issue detection from uploaded photos
- **Offline Mode**: Smart rule-based fallback (no API key needed)

### Offline Fallback
The platform works **without a Gemini API key** using intelligent rule-based responses for:
- Tourism queries & itineraries
- Traffic information
- Emergency contacts
- Food recommendations
- Civic issue categorization (mock analysis)

---

## 🗺️ Maps

Built with **Folium + OpenStreetMap + CartoDB Dark tiles**:
- 🧳 Tourist attraction markers with info popups
- 🔥 Complaint density heatmaps
- 🟢🟡🔴 Color-coded traffic congestion circles
- 🏥 Emergency services with distance calculation
- 🗺️ Mini-map overlay for navigation context

---

## 🏙️ City Health Score System

Each area is scored across 5 dimensions:

| Dimension | Weight | Data Source |
|-----------|--------|-------------|
| Traffic Flow | 20% | Live traffic data |
| Public Safety | 25% | Police reports |
| Cleanliness | 20% | Sanitation complaints |
| Infrastructure | 20% | Civic reports |
| Tourist Activity | 15% | Footfall analytics |

**Grade Scale:** A+ (90+) → A (85+) → B+ (80+) → B (75+) → C+ (70+) → C

---

## 🚀 Deployment

### Docker (Recommended)
```bash
docker build -t nagara-ai .
docker run -p 8501:8501 -p 8000:8000 -e GEMINI_API_KEY=your_key nagara-ai
```

### Cloud Platforms
- **Streamlit Cloud**: Connect GitHub repo → deploy automatically
- **Render / Railway**: Use `Procfile` for FastAPI
- **Google Cloud Run**: Container-based deployment

### Environment Variables for Production
```
GEMINI_API_KEY=your_production_key
DEBUG=False
SECRET_KEY=your-random-secret-key
DATABASE_URL=postgresql://user:pass@host:5432/nagara_db
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit 1.32+, Custom CSS |
| Backend | FastAPI, Uvicorn |
| Database | SQLite (dev) / PostgreSQL (prod) |
| AI | Google Gemini 1.5 Flash |
| Maps | Folium, OpenStreetMap, CartoDB |
| Language | Python 3.10+ |

---

## 📄 License

MIT License – Open source for hackathon and educational use.

---

## 🙏 Acknowledgments

- **Google Gemini AI** – Natural language & vision intelligence
- **OpenStreetMap** – Open geospatial data
- **Streamlit** – Rapid Python web app framework
- **Folium** – Python mapping library
- **GHMC Hyderabad** – City data inspiration

---

*Built with ❤️ for Smart Cities · Nagara AI Team*
