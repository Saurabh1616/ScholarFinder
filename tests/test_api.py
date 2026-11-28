"""
Integration Tests for ScholarFinder India REST API & Live Sync
"""

import pytest
from app import app
from scholarfinder.database import init_db


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        with app.app_context():
            init_db(force_reseed=True)
        yield client


def test_api_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "healthy"
    assert data["currency"] == "INR (₹)"
    assert data["service"] == "ScholarFinder India"


def test_api_get_scholarships(client):
    res = client.get("/api/scholarships")
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert data["count"] > 0
    assert len(data["scholarships"]) > 0


def test_api_search_filter_reliance(client):
    res = client.get("/api/scholarships?q=Reliance")
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert data["count"] >= 1
    for s in data["scholarships"]:
        searchable = f"{s['title']} {s['provider']}".lower()
        assert "reliance" in searchable


def test_api_state_domicile_filter(client):
    res = client.get("/api/scholarships?state_domicile=Maharashtra")
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert data["count"] >= 1


def test_api_live_sync_endpoint(client):
    res = client.post("/api/sync/scholarships")
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert "schemes_added" in data
    assert "schemes_updated" in data


def test_api_sync_status(client):
    res = client.get("/api/sync/status")
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert "sync_info" in data
    assert data["total_active_scholarships"] > 0


def test_api_match_endpoint_indian(client):
    payload = {
        "education_level": "Undergraduate (B.Tech / MBBS / B.Sc / B.Com / BA)",
        "major": "Engineering & Tech",
        "percentage": 82.0,
        "state_domicile": "Maharashtra",
        "annual_family_income": 200000,
        "social_category": "OBC",
        "gender": "Female"
    }
    res = client.post("/api/match", json=payload)
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert data["total_matched"] > 0
    assert "₹" in data["total_potential_funding_formatted"]
    first = data["matches"][0]
    assert "match_score" in first
    assert "breakdown" in first


def test_api_partner_inquiry_valid(client):
    payload = {
        "institution_name": "BITS Pilani",
        "contact_name": "Dean of Student Affairs",
        "contact_email": "dean.sa@pilani.bits-pilani.ac.in",
        "institution_type": "Deemed University",
        "partnership_tier": "Tier 2: Talent Pipeline Sponsor (₹5 Lakhs/yr)",
        "estimated_scholarship_budget": "₹50 Lakhs - ₹2 Crores",
        "state_location": "All India",
        "message": "Interested in targeted STEM applicant pipeline."
    }
    res = client.post("/api/partners/inquire", json=payload)
    assert res.status_code == 201
    data = res.get_json()
    assert data["success"] is True
    assert "inquiry_id" in data


def test_api_export_csv_inr(client):
    res = client.get("/api/export/scholarships?format=csv")
    assert res.status_code == 200
    assert res.headers["Content-Type"].startswith("text/csv")
    assert b"Amount (INR)" in res.data
    assert b"Reliance" in res.data
