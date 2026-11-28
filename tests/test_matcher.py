"""
Unit Tests for ScholarFinder Matching Engine
"""

import pytest
from datetime import date, timedelta
from scholarfinder.models import Scholarship, StudentProfile
from scholarfinder.matcher import (
    ScholarshipMatcher,
    match_majors,
    match_education,
    match_gpa,
    match_location_and_citizenship,
    match_need_and_demographics,
    match_deadline_urgency
)


@pytest.fixture
def sample_scholarships():
    future_date = (date.today() + timedelta(days=45)).strftime("%Y-%m-%d")
    return [
        Scholarship(
            id="stem-undergrad-grant",
            title="STEM Undergrad Grant",
            provider="Tech Alliance",
            amount=10000,
            amount_display="$10,000",
            renewable=True,
            deadline=future_date,
            education_levels=["Undergraduate"],
            majors=["Computer Science", "Engineering"],
            min_gpa=3.2,
            locations=["United States"],
            citizenship_requirements=["US Citizen", "Permanent Resident"],
            financial_need="Considered",
            demographics=["Women in STEM"],
            description="Grant for women pursuing CS/Engineering.",
            requirements=["Transcript", "Essay"],
            application_url="https://example.com/apply",
            verified=True,
            is_partner_sponsored=True,
            partner_name="Tech Alliance",
            featured=True,
            tags=["STEM", "Tech"]
        ),
        Scholarship(
            id="california-need-grant",
            title="California Opportunity Grant",
            provider="Golden State Aid",
            amount=5000,
            amount_display="$5,000",
            renewable=False,
            deadline=future_date,
            education_levels=["Undergraduate", "Community College"],
            majors=["All Majors"],
            min_gpa=2.5,
            locations=["California"],
            citizenship_requirements=["Any"],
            financial_need="Required",
            demographics=["First Generation"],
            description="Need-based grant for California students.",
            requirements=["FAFSA"],
            application_url="https://example.com/ca",
            verified=True,
            is_partner_sponsored=False,
            featured=False,
            tags=["California", "Need-Based"]
        )
    ]


def test_match_majors_exact():
    score, strengths, cons = match_majors("Computer Science", ["Computer Science", "Engineering"])
    assert score == 25.0
    assert "Computer Science" in strengths[0]
    assert len(cons) == 0


def test_match_majors_stem_group():
    score, strengths, cons = match_majors("Software Engineering", ["Computer Science", "STEM"])
    assert score >= 20.0
    assert any("STEM" in s for s in strengths)


def test_match_majors_all_majors():
    score, strengths, cons = match_majors("Philosophy", ["All Majors"])
    assert score == 18.0
    assert "all fields" in strengths[0].lower()


def test_match_majors_incompatible():
    score, strengths, cons = match_majors("Philosophy", ["Nursing", "Medicine"])
    assert score == 0.0
    assert len(cons) > 0


def test_match_education_undergrad():
    score, strengths, cons, ok = match_education("Undergraduate", ["Undergraduate", "High School Senior"])
    assert ok is True
    assert score == 25.0


def test_match_education_incompatible():
    score, strengths, cons, ok = match_education("Graduate", ["High School Senior"])
    assert ok is False
    assert score == 0.0


def test_match_gpa_exceeds():
    score, strengths, cons, ok = match_gpa(3.8, 3.2)
    assert ok is True
    assert score == 20.0


def test_match_gpa_below():
    score, strengths, cons, ok = match_gpa(2.5, 3.5)
    assert ok is False
    assert score == 0.0


def test_location_and_citizenship_match(sample_scholarships):
    sch = sample_scholarships[0]
    student = StudentProfile(
        education_level="Undergraduate",
        major="Computer Science",
        gpa=3.5,
        country="United States",
        state="California",
        citizenship="US Citizen"
    )
    score, strengths, cons, ok = match_location_and_citizenship(student, sch)
    assert ok is True
    assert score >= 14.0


def test_scholarship_matcher_evaluation(sample_scholarships):
    matcher = ScholarshipMatcher(sample_scholarships)
    student = StudentProfile(
        education_level="Undergraduate",
        major="Computer Science",
        gpa=3.7,
        country="United States",
        state="California",
        citizenship="US Citizen",
        financial_need=True,
        first_generation=True,
        demographics=["Women in STEM"]
    )

    results = matcher.match_student(student, eligible_only=True)
    assert len(results) == 2
    top = results[0]
    assert top.match_score >= 80
    assert top.is_eligible is True
    assert len(top.breakdown.strengths) > 0
