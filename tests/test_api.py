"""
Integration Tests for ScholarFinder REST API & Web Endpoints
"""

import pytest
import json
from app import app
from scholarfinder.database import init_db


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        with app.app_context():
            init_db()
        yield client


def test_api_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "healthy"
    assert data["service"] == "ScholarFinder"


def test_api_get_scholarships(client):
    res = client.get("/api/scholarships")
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert data["count"] > 0
    assert len(data["scholarships"]) > 0


def test_api_search_filter(client):
    res = client.get("/api/scholarships?q=Google")
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    for s in data["scholarships"]:
        searchable = f"{s['title']} {s['provider']} {s['description']}".lower()
        assert "google" in searchable


def test_api_get_single_scholarship(client):
    res = client.get("/api/scholarships/gates-scholarship-2027")
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert data["scholarship"]["id"] == "gates-scholarship-2027"


def test_api_get_single_scholarship_not_found(client):
    res = client.get("/api/scholarships/unknown-id-404")
    assert res.status_code == 404
    data = res.get_json()
    assert data["success"] is False


def test_api_match_endpoint(client):
    payload = {
        "education_level": "Undergraduate",
        "major": "Computer Science",
        "gpa": 3.75,
        "country": "United States",
        "state": "California",
        "citizenship": "US Citizen",
        "financial_need": True,
        "first_generation": True,
        "demographics": ["Women in STEM"]
    }
    res = client.post("/api/match", json=payload)
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert data["total_matched"] > 0
    assert "matches" in data
    first = data["matches"][0]
    assert "match_score" in first
    assert "breakdown" in first


def test_api_partner_inquiry_valid(client):
    payload = {
        "institution_name": "University of California System",
        "contact_name": "Dean Sarah Chen",
        "contact_email": "schen@ucop.edu",
        "institution_type": "University / College",
        "partnership_tier": "Tier 2: Talent Pipeline Sponsor ($10,000/yr)",
        "estimated_scholarship_budget": "$50,000 - $250,000",
        "message": "Interested in targeted STEM applicant pipeline."
    }
    res = client.post("/api/partners/inquire", json=payload)
    assert res.status_code == 201
    data = res.get_json()
    assert data["success"] is True
    assert "inquiry_id" in data


def test_api_partner_inquiry_missing_fields(client):
    payload = {
        "institution_name": "Incomplete University"
    }
    res = client.post("/api/partners/inquire", json=payload)
    assert res.status_code == 400
    data = res.get_json()
    assert data["success"] is False


def test_api_partner_submit_scholarship(client):
    payload = {
        "title": "Quantum Computing Pioneer Award",
        "provider": "Apex Quantum Labs",
        "amount": 15000,
        "deadline": "2027-05-30",
        "min_gpa": 3.4,
        "description": "Fellowship for students researching quantum algorithms.",
        "education_levels": ["Graduate", "Doctoral"],
        "majors": ["Computer Science", "Physics"]
    }
    res = client.post("/api/partners/scholarships", json=payload)
    assert res.status_code == 201
    data = res.get_json()
    assert data["success"] is True
    assert data["scholarship"]["title"] == "Quantum Computing Pioneer Award"


def test_api_export_csv(client):
    res = client.get("/api/export/scholarships?format=csv")
    assert res.status_code == 200
    assert res.headers["Content-Type"].startswith("text/csv")
    assert b"Title" in res.data
    assert b"Gates" in res.data
