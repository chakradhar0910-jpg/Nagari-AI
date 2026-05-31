"""
Nagara AI – Database Manager
Member 3: Database & Data Layer
Handles SQLite initialization and all CRUD operations.
"""

import sqlite3
import os
import json
from datetime import datetime, timedelta
import random

DB_DIR = os.path.join(os.path.dirname(__file__))
MAIN_DB = os.path.join(DB_DIR, "nagara.db")


# ─── Connection Helper ────────────────────────────────────────────────────────
def get_conn():
    conn = sqlite3.connect(MAIN_DB, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


# ─── Schema Creation ──────────────────────────────────────────────────────────
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    username    TEXT UNIQUE NOT NULL,
    email       TEXT UNIQUE,
    role        TEXT DEFAULT 'citizen',
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS complaints (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER,
    category     TEXT NOT NULL,
    severity     TEXT DEFAULT 'medium',
    description  TEXT,
    location     TEXT,
    latitude     REAL,
    longitude    REAL,
    status       TEXT DEFAULT 'pending',
    image_path   TEXT,
    ai_analysis  TEXT,
    created_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
    resolved_at  DATETIME
);

CREATE TABLE IF NOT EXISTS tourist_places (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    category    TEXT,
    description TEXT,
    latitude    REAL,
    longitude   REAL,
    rating      REAL DEFAULT 4.0,
    entry_fee   TEXT,
    timings     TEXT,
    best_time   TEXT,
    image_url   TEXT,
    tags        TEXT
);

CREATE TABLE IF NOT EXISTS traffic_data (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    zone        TEXT NOT NULL,
    road_name   TEXT,
    congestion  INTEGER DEFAULT 50,
    speed       INTEGER DEFAULT 30,
    incidents   INTEGER DEFAULT 0,
    latitude    REAL,
    longitude   REAL,
    recorded_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS emergency_services (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    type        TEXT NOT NULL,
    address     TEXT,
    phone       TEXT,
    latitude    REAL,
    longitude   REAL,
    available   INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS events (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    description TEXT,
    venue       TEXT,
    date_start  DATE,
    date_end    DATE,
    category    TEXT,
    entry_fee   TEXT,
    latitude    REAL,
    longitude   REAL
);

CREATE TABLE IF NOT EXISTS analytics_data (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    metric_name TEXT NOT NULL,
    metric_value REAL,
    area        TEXT,
    recorded_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS chat_logs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id  TEXT,
    role        TEXT,
    message     TEXT,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""


# ─── Seed Data ────────────────────────────────────────────────────────────────
TOURIST_PLACES = [
    ("Charminar", "Heritage", "Iconic 16th-century mosque and monument.", 17.3616, 78.4747, 4.6, "₹25", "9AM–5PM", "Morning", "['heritage','monument','history']"),
    ("Golconda Fort", "Heritage", "Magnificent 16th-century fort with light & sound show.", 17.3833, 78.4011, 4.5, "₹15", "9AM–5PM", "Evening", "['fort','history','light-show']"),
    ("Salar Jung Museum", "Museum", "One of India's largest one-man collection museums.", 17.3716, 78.4804, 4.4, "₹20", "10AM–5PM", "Morning", "['museum','art','history']"),
    ("Hussain Sagar", "Nature", "Heart-shaped lake with Buddha statue.", 17.4239, 78.4738, 4.3, "Free", "Always", "Evening", "['lake','nature','photography']"),
    ("Ramoji Film City", "Entertainment", "World's largest film studio complex.", 17.2543, 78.6808, 4.5, "₹1500", "9AM–6PM", "Morning", "['entertainment','film','family']"),
    ("Birla Mandir", "Temple", "Beautiful white marble temple on a hillock.", 17.4062, 78.4691, 4.5, "Free", "7AM–12PM, 3PM–9PM", "Evening", "['temple','spiritual','architecture']"),
    ("Chowmahalla Palace", "Heritage", "Former seat of the Asaf Jahi dynasty.", 17.3587, 78.4700, 4.3, "₹80", "10AM–5PM", "Morning", "['palace','heritage','royal']"),
    ("NTR Gardens", "Nature", "Lush green park with children's rides.", 17.4178, 78.4635, 4.1, "₹20", "8AM–8PM", "Morning", "['park','nature','family']"),
    ("Nehru Zoological Park", "Nature", "One of India's largest zoos.", 17.3490, 78.4511, 4.3, "₹50", "8:30AM–5PM", "Morning", "['zoo','nature','wildlife']"),
    ("Snow World", "Entertainment", "Indoor snow theme park.", 17.4435, 78.4482, 4.0, "₹600", "11AM–9PM", "Afternoon", "['entertainment','family','unique']"),
    ("Qutb Shahi Tombs", "Heritage", "Necropolis of the Qutb Shahi rulers.", 17.3939, 78.4025, 4.4, "₹15", "9:30AM–5:30PM", "Morning", "['heritage','tombs','history']"),
    ("Lumbini Park", "Nature", "Urban park with laser show and boat rides.", 17.4185, 78.4763, 4.0, "₹30", "9AM–9PM", "Evening", "['park','boating','laser']"),
]

EMERGENCY_SERVICES = [
    ("Apollo Hospitals Jubilee Hills", "hospital", "Road No. 72, Jubilee Hills", "040-23607777", 17.4268, 78.4074),
    ("KIMS Hospital", "hospital", "1-112/86, Minister Road, Secunderabad", "040-44885000", 17.4393, 78.4979),
    ("Yashoda Hospital Hitech City", "hospital", "Alexander Road, Hitech City", "040-45674567", 17.4504, 78.3806),
    ("Hyderabad City Police HQ", "police", "Basheerbagh, Hyderabad", "040-27852028", 17.3980, 78.4786),
    ("Madhapur Police Station", "police", "Madhapur, Hyderabad", "040-27852196", 17.4486, 78.3908),
    ("Banjara Hills Police Station", "police", "Road No. 12, Banjara Hills", "040-27852157", 17.4156, 78.4347),
    ("Hyderabad Fire Station", "fire", "Abids, Hyderabad", "040-23263266", 17.3906, 78.4764),
    ("Secunderabad Fire Station", "fire", "Secunderabad", "040-27814101", 17.4399, 78.4983),
    ("Gachibowli Fire Station", "fire", "Gachibowli, Hyderabad", "040-23260101", 17.4435, 78.3649),
    ("NIMHANS Hyderabad", "hospital", "Erragadda, Hyderabad", "040-23268000", 17.4426, 78.4347),
    ("Traffic Control Room", "police", "Basheerbagh", "040-27852425", 17.3976, 78.4782),
    ("Disaster Management", "emergency", "GHMC HQ", "040-21111111", 17.3859, 78.4742),
]

TRAFFIC_ZONES = [
    ("Madhapur", "Hitech City Main Road",         72, 18, 2, 17.4486, 78.3908),
    ("Gachibowli", "Outer Ring Road",              45, 55, 0, 17.4435, 78.3649),
    ("Banjara Hills", "Road No. 12",               65, 22, 1, 17.4156, 78.4347),
    ("Jubilee Hills", "Check Post Road",           58, 28, 0, 17.4268, 78.4074),
    ("Secunderabad", "MG Road",                    80, 15, 3, 17.4399, 78.4983),
    ("Charminar", "Laad Bazaar",                   88, 10, 1, 17.3616, 78.4747),
    ("KPHB",   "JNTU Road",                        60, 25, 0, 17.4963, 78.3919),
    ("Kukatpally", "KPHB Main Road",               70, 20, 2, 17.4947, 78.3996),
    ("Ameerpet", "SR Nagar Road",                  75, 18, 1, 17.4376, 78.4483),
    ("LB Nagar", "Sardar Patel Road",              55, 32, 0, 17.3533, 78.5497),
]

EVENTS = [
    ("Hyderabad Literary Festival", "Annual gathering of writers and readers.", "HICC Novotel", "2025-01-24", "2025-01-26", "Culture", "Free"),
    ("Golconda Light & Sound Show", "Nightly show at Golconda Fort.", "Golconda Fort", "2025-01-01", "2025-12-31", "Heritage", "₹130"),
    ("Hyderabad Marathon", "Annual city marathon.", "Hussain Sagar", "2025-02-02", "2025-02-02", "Sports", "₹500"),
    ("Numaish Exhibition", "Annual trade fair.", "Exhibition Grounds, Nampally", "2025-01-01", "2025-02-28", "Shopping", "₹5"),
    ("Ramzan Food Fest", "Charminar area food festival during Ramzan.", "Charminar", "2025-03-01", "2025-03-30", "Food", "Free"),
    ("Tech Summit Hyderabad", "Annual technology conference.", "HITEX Exhibition Center", "2025-04-10", "2025-04-12", "Technology", "₹2000"),
]


def seed_data(conn):
    """Populate tables with realistic Hyderabad data."""
    cur = conn.cursor()

    # Tourist places
    cur.execute("SELECT COUNT(*) FROM tourist_places")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO tourist_places (name,category,description,latitude,longitude,rating,entry_fee,timings,best_time,tags) VALUES (?,?,?,?,?,?,?,?,?,?)",
            TOURIST_PLACES,
        )

    # Emergency services
    cur.execute("SELECT COUNT(*) FROM emergency_services")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO emergency_services (name,type,address,phone,latitude,longitude) VALUES (?,?,?,?,?,?)",
            EMERGENCY_SERVICES,
        )

    # Traffic data
    cur.execute("SELECT COUNT(*) FROM traffic_data")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO traffic_data (zone,road_name,congestion,speed,incidents,latitude,longitude) VALUES (?,?,?,?,?,?,?)",
            TRAFFIC_ZONES,
        )

    # Events
    cur.execute("SELECT COUNT(*) FROM events")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO events (title,description,venue,date_start,date_end,category,entry_fee) VALUES (?,?,?,?,?,?,?)",
            EVENTS,
        )

    # Sample complaints
    cur.execute("SELECT COUNT(*) FROM complaints")
    if cur.fetchone()[0] == 0:
        sample_complaints = [
            ("pothole",      "high",   "Large pothole near Madhapur junction", "Madhapur", 17.4486, 78.3908, "in_progress"),
            ("garbage",      "medium", "Garbage dump near Kukatpally bus stop", "Kukatpally", 17.4947, 78.3996, "pending"),
            ("streetlight",  "low",    "Broken streetlight on Banjara Hills Rd", "Banjara Hills", 17.4156, 78.4347, "resolved"),
            ("water_leakage","high",   "Water pipe burst near Gachibowli circle", "Gachibowli", 17.4435, 78.3649, "in_progress"),
            ("road_damage",  "medium", "Road damage after rains at Ameerpet", "Ameerpet", 17.4376, 78.4483, "pending"),
            ("pothole",      "low",    "Small pothole on Film Nagar road", "Film Nagar", 17.4198, 78.4045, "resolved"),
        ]
        for row in sample_complaints:
            cur.execute(
                "INSERT INTO complaints (category,severity,description,location,latitude,longitude,status) VALUES (?,?,?,?,?,?,?)",
                row,
            )

    # Analytics seed
    cur.execute("SELECT COUNT(*) FROM analytics_data")
    if cur.fetchone()[0] == 0:
        metrics = []
        areas = ["Madhapur", "Gachibowli", "Banjara Hills", "Jubilee Hills", "Charminar", "Secunderabad"]
        for i in range(30):
            day = datetime.now() - timedelta(days=29 - i)
            for area in areas:
                metrics.append(("tourist_count", random.randint(200, 2000), area, day.strftime("%Y-%m-%d %H:%M:%S")))
                metrics.append(("complaint_count", random.randint(0, 15), area, day.strftime("%Y-%m-%d %H:%M:%S")))
                metrics.append(("health_score", random.randint(65, 95), area, day.strftime("%Y-%m-%d %H:%M:%S")))
        cur.executemany(
            "INSERT INTO analytics_data (metric_name,metric_value,area,recorded_at) VALUES (?,?,?,?)",
            metrics,
        )

    conn.commit()


# ─── Public Init ──────────────────────────────────────────────────────────────
def init_database():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = get_conn()
    conn.executescript(SCHEMA)
    seed_data(conn)
    conn.close()


# ─── Query Helpers ────────────────────────────────────────────────────────────
def fetch_all(query: str, params=()):
    conn = get_conn()
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def fetch_one(query: str, params=()):
    conn = get_conn()
    row = conn.execute(query, params).fetchone()
    conn.close()
    return dict(row) if row else None


def execute(query: str, params=()):
    conn = get_conn()
    cur = conn.execute(query, params)
    conn.commit()
    last_id = cur.lastrowid
    conn.close()
    return last_id


# ─── Complaint CRUD ───────────────────────────────────────────────────────────
def insert_complaint(category, severity, description, location, lat, lon, status="pending", image_path=None, ai_analysis=None):
    return execute(
        "INSERT INTO complaints (category,severity,description,location,latitude,longitude,status,image_path,ai_analysis) VALUES (?,?,?,?,?,?,?,?,?)",
        (category, severity, description, location, lat, lon, status, image_path, ai_analysis),
    )


def get_complaints(status=None):
    if status:
        return fetch_all("SELECT * FROM complaints WHERE status=? ORDER BY created_at DESC", (status,))
    return fetch_all("SELECT * FROM complaints ORDER BY created_at DESC")


def update_complaint_status(complaint_id, status):
    execute("UPDATE complaints SET status=?, resolved_at=CURRENT_TIMESTAMP WHERE id=?", (status, complaint_id))


# ─── Tourism Queries ──────────────────────────────────────────────────────────
def get_tourist_places(category=None):
    if category:
        return fetch_all("SELECT * FROM tourist_places WHERE category=? ORDER BY rating DESC", (category,))
    return fetch_all("SELECT * FROM tourist_places ORDER BY rating DESC")


def get_events():
    return fetch_all("SELECT * FROM events ORDER BY date_start")


# ─── Traffic Queries ──────────────────────────────────────────────────────────
def get_traffic_data():
    return fetch_all("SELECT * FROM traffic_data ORDER BY congestion DESC")


def update_traffic(zone, congestion, speed):
    execute("UPDATE traffic_data SET congestion=?, speed=?, recorded_at=CURRENT_TIMESTAMP WHERE zone=?", (congestion, speed, zone))


# ─── Emergency Queries ────────────────────────────────────────────────────────
def get_emergency_services(service_type=None):
    if service_type:
        return fetch_all("SELECT * FROM emergency_services WHERE type=? AND available=1", (service_type,))
    return fetch_all("SELECT * FROM emergency_services WHERE available=1")


# ─── Analytics ────────────────────────────────────────────────────────────────
def get_analytics(metric_name, area=None, days=30):
    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    if area:
        return fetch_all(
            "SELECT * FROM analytics_data WHERE metric_name=? AND area=? AND recorded_at>=? ORDER BY recorded_at",
            (metric_name, area, since),
        )
    return fetch_all(
        "SELECT * FROM analytics_data WHERE metric_name=? AND recorded_at>=? ORDER BY recorded_at",
        (metric_name, since),
    )


def log_chat(session_id, role, message):
    execute("INSERT INTO chat_logs (session_id,role,message) VALUES (?,?,?)", (session_id, role, message))
