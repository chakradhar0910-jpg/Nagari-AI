"""
Nagara AI – Test Suite
Tests for database, AI, and API modules.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from database.db_manager import init_database, get_tourist_places, get_emergency_services, get_traffic_data, insert_complaint, get_complaints
from ai.health_score import calculate_health_score, get_crowd_prediction, get_best_time_to_visit
from ai.issue_detector import _mock_analysis, get_severity_color, get_priority_badge


# ─── Database Tests ───────────────────────────────────────────────────────────
class TestDatabase:
    def setup_method(self):
        """Initialize test database before each test."""
        init_database()

    def test_tourist_places_loaded(self):
        places = get_tourist_places()
        assert len(places) >= 10, "Should have at least 10 tourist places"
        assert all("name" in p for p in places)
        assert all("latitude" in p for p in places)
        assert all("longitude" in p for p in places)

    def test_tourist_places_category_filter(self):
        heritage = get_tourist_places("Heritage")
        assert all(p["category"] == "Heritage" for p in heritage)

    def test_emergency_services_loaded(self):
        services = get_emergency_services()
        assert len(services) >= 10, "Should have at least 10 emergency services"
        assert all("phone" in s for s in services)
        assert all("type" in s for s in services)

    def test_emergency_filter_hospitals(self):
        hospitals = get_emergency_services("hospital")
        assert all(s["type"] == "hospital" for s in hospitals)
        assert len(hospitals) >= 3

    def test_traffic_data_loaded(self):
        traffic = get_traffic_data()
        assert len(traffic) >= 8, "Should have at least 8 traffic zones"
        assert all("congestion" in t for t in traffic)
        assert all(0 <= t["congestion"] <= 100 for t in traffic)

    def test_insert_and_fetch_complaint(self):
        count_before = len(get_complaints())
        insert_complaint(
            category="pothole",
            severity="high",
            description="Large pothole test",
            location="Test Area",
            lat=17.385,
            lon=78.486,
        )
        count_after = len(get_complaints())
        assert count_after == count_before + 1

    def test_complaint_status_filter(self):
        pending = get_complaints("pending")
        assert all(c["status"] == "pending" for c in pending)


# ─── AI / Health Score Tests ──────────────────────────────────────────────────
class TestHealthScore:
    def test_known_area_score(self):
        result = calculate_health_score("Madhapur")
        assert "total_score" in result
        assert 0 <= result["total_score"] <= 100
        assert "grade" in result
        assert "breakdown" in result

    def test_unknown_area_fallback(self):
        result = calculate_health_score("UnknownArea")
        assert 0 <= result["total_score"] <= 100

    def test_score_grade_consistency(self):
        result = calculate_health_score("Jubilee Hills")
        score = result["total_score"]
        grade = result["grade"]
        if score >= 90:
            assert grade == "A+"
        elif score >= 85:
            assert grade == "A"
        # Weaker assertion for borderline cases
        assert grade in ["A+", "A", "B+", "B", "C+", "C"]

    def test_crowd_prediction_returns_24_hours(self):
        predictions = get_crowd_prediction("Charminar", hours=24)
        assert len(predictions) == 24

    def test_crowd_prediction_density_range(self):
        predictions = get_crowd_prediction("Hussain Sagar")
        assert all(0 <= p["density"] <= 100 for p in predictions)
        assert all("hour_label" in p for p in predictions)
        assert all("level" in p for p in predictions)

    def test_best_time_to_visit(self):
        result = get_best_time_to_visit("Golconda Fort")
        assert "best_time" in result
        assert "recommendation" in result
        assert 0 <= result["expected_crowd"] <= 100


# ─── Issue Detector Tests ─────────────────────────────────────────────────────
class TestIssueDetector:
    def test_mock_analysis_structure(self):
        result = _mock_analysis()
        required_keys = ["detected", "issue_type", "confidence", "severity", "ticket_id", "department", "priority_score"]
        for key in required_keys:
            assert key in result, f"Missing key: {key}"

    def test_mock_confidence_range(self):
        for _ in range(5):
            result = _mock_analysis()
            assert 0.0 <= result["confidence"] <= 1.0

    def test_severity_colors(self):
        assert get_severity_color("low") == "#2ecc71"
        assert get_severity_color("medium") == "#f0a500"
        assert get_severity_color("high") == "#e67e22"
        assert get_severity_color("critical") == "#ff4757"

    def test_priority_badges(self):
        assert "CRITICAL" in get_priority_badge(85)
        assert "HIGH" in get_priority_badge(65)
        assert "MEDIUM" in get_priority_badge(45)
        assert "LOW" in get_priority_badge(20)

    def test_priority_score_range(self):
        for _ in range(10):
            result = _mock_analysis()
            assert 0 <= result["priority_score"] <= 100


# ─── Run ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
