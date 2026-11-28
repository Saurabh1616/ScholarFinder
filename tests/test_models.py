"""
Tests for Data Models & Persistence
"""

from scholarfinder.models import Scholarship, StudentProfile, PartnerInquiry
from scholarfinder.database import (
    init_db,
    get_all_scholarships,
    get_scholarship_by_id,
    add_scholarship
)


def test_scholarship_to_dict():
    sch = Scholarship(
        id="test-sch",
        title="Test Award",
        provider="Test Org",
        amount=5000,
        amount_display="$5,000",
        renewable=True,
        deadline="2027-12-31",
        education_levels=["Undergraduate"],
        majors=["Computer Science"]
    )
    d = sch.to_dict()
    assert d["id"] == "test-sch"
    assert d["amount"] == 5000
    assert d["days_remaining"] is not None
    assert d["is_expired"] is False


def test_student_profile_from_dict():
    data = {
        "education_level": "Graduate",
        "major": "Data Science",
        "gpa": "3.85",
        "country": "Canada",
        "citizenship": "Permanent Resident",
        "financial_need": True,
        "first_generation": False,
        "demographics": ["Women in STEM"]
    }
    p = StudentProfile.from_dict(data)
    assert p.education_level == "Graduate"
    assert p.major == "Data Science"
    assert p.gpa == 3.85
    assert p.country == "Canada"
    assert p.financial_need is True
    assert "Women in STEM" in p.demographics


def test_database_insert_and_retrieve():
    init_db()
    sch = Scholarship(
        id="db-test-sch",
        title="Database Test Award",
        provider="Test Foundation",
        amount=12000,
        amount_display="$12,000",
        renewable=False,
        deadline="2027-11-15",
        education_levels=["Undergraduate"],
        majors=["Engineering"]
    )
    add_scholarship(sch)
    retrieved = get_scholarship_by_id("db-test-sch")
    assert retrieved is not None
    assert retrieved.title == "Database Test Award"
    assert retrieved.amount == 12000
