"""Session state manager for Nagara AI"""
import streamlit as st

def init_session():
    defaults = {
        "role": "🧳 Tourist",
        "user_id": "guest_001",
        "chat_history": [],
        "reported_issues": [],
        "current_location": {"lat": 17.3850, "lon": 78.4867, "city": "Hyderabad"},
        "itinerary": [],
        "selected_area": "Hyderabad",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val
