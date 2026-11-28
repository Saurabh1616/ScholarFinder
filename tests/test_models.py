"""
Tests for Indian Data Models & Persistence
"""

from scholarfinder.models import Scholarship, StudentProfile, PartnerInquiry
from scholarfinder.database import (
    init_db,
    get_all_scholarships,
    get_scholarship_by_id,
    add_scholarship
)


def test_scholarship_to_dict_inr():
    sch = Scholarship(
        id="test-indian-sch",
        title="Test India Fellowship",
        provider="Test National Trust",
        amount=150000,
        amount_display="₹1,50,000 per annum",
        renewable=True,
        deadline="2027-12-31",
        education_levels=["Undergraduate (B.Tech / MBBS / B.Sc / B.Com / BA)"],
        majors=["Engineering & Tech"],
        min_percentage=65.0,
        max_annual_income=600000,
        locations=["Maharashtra", "All India"]
    )
    d = sch.to_dict()
    assert d["id"] == "test-indian-sch"
    assert d["amount"] == 150000
    assert "₹" in d["amount_display"]
    assert d["days_remaining"] is not None
    assert d["is_expired"] is False


def test_student_profile_from_dict_indian():
    data = {
        "education_level": "Undergraduate",
        "major": "Computer Science",
        "gpa": "8.5",  # CGPA
        "state_domicile": "Karnataka",
        "annual_family_income": 350000,
        "social_category": "OBC",
        "gender": "Female",
        "is_single_girl_child": True
    }
    p = StudentProfile.from_dict(data)
    assert p.education_level == "Undergraduate"
    assert p.major == "Computer Science"
    assert p.percentage >= 80.0  # Converted from 8.5 CGPA
    assert p.state_domicile == "Karnataka"
    assert p.annual_family_income == 350000
    assert p.gender == "Female"
    assert p.is_single_girl_child is True


def test_database_insert_and_retrieve_inr():
    init_db(force_reseed=False)
    sch = Scholarship(
        id="db-test-inr-sch",
        title="Indian Rural Talent Award",
        provider="Gramin Education Trust",
        amount=75000,
        amount_display="₹75,000",
        renewable=True,
        deadline="2027-10-15",
        education_levels=["Class 12"],
        majors=["All Streams"],
        min_percentage=55.0,
        max_annual_income=250000,
        locations=["Uttar Pradesh"]
    )
    add_scholarship(sch)
    retrieved = get_scholarship_by_id("db-test-inr-sch")
    assert retrieved is not None
    assert retrieved.title == "Indian Rural Talent Award"
    assert retrieved.amount == 75000
    assert retrieved.max_annual_income == 250000
