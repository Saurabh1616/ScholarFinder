"""
Unit Tests for ScholarFinder Indian Matching Engine
"""

import pytest
from datetime import date, timedelta
from scholarfinder.models import Scholarship, StudentProfile
from scholarfinder.matcher import (
    ScholarshipMatcher,
    match_education_indian,
    match_stream_indian,
    match_percentage_indian,
    match_income_indian,
    match_domicile_indian,
    match_social_category_and_gender
)


@pytest.fixture
def sample_indian_scholarships():
    future_date = (date.today() + timedelta(days=45)).strftime("%Y-%m-%d")
    return [
        Scholarship(
            id="reliance-ug-test",
            title="Reliance Foundation UG Scholarship",
            provider="Reliance Foundation",
            amount=200000,
            amount_display="₹2,00,000",
            renewable=True,
            deadline=future_date,
            education_levels=["Undergraduate (B.Tech / MBBS / B.Sc / B.Com / BA)"],
            majors=["All Streams", "Engineering & Tech"],
            min_percentage=60.0,
            max_annual_income=1500000,
            locations=["All India"],
            social_categories=["All Categories"],
            gender_preference="All",
            portal_type="Corporate CSR",
            financial_need="Considered"
        ),
        Scholarship(
            id="mahadbt-ebc-test",
            title="MahaDBT Rajarshi Shahu EBC",
            provider="Govt of Maharashtra",
            amount=80000,
            amount_display="50% Tuition Fee Reimbursement",
            renewable=True,
            deadline=future_date,
            education_levels=["Undergraduate (B.Tech / MBBS / B.Sc / B.Com / BA)"],
            majors=["All Streams", "Engineering & Tech"],
            min_percentage=50.0,
            max_annual_income=800000,
            locations=["Maharashtra"],
            social_categories=["General", "EWS"],
            gender_preference="All",
            portal_type="State Government",
            financial_need="Required"
        ),
        Scholarship(
            id="aicte-pragati-test",
            title="AICTE Pragati Scholarship for Girls",
            provider="AICTE",
            amount=50000,
            amount_display="₹50,000 per annum",
            renewable=True,
            deadline=future_date,
            education_levels=["Undergraduate (B.Tech / MBBS / B.Sc / B.Com / BA)"],
            majors=["Engineering & Tech"],
            min_percentage=50.0,
            max_annual_income=800000,
            locations=["All India"],
            social_categories=["All Categories"],
            gender_preference="Girls Only",
            portal_type="Central Government (NSP)",
            financial_need="Considered"
        )
    ]


def test_education_match_indian():
    score, str_list, cons, ok = match_education_indian(
        "Undergraduate (B.Tech / MBBS / B.Sc / B.Com / BA)",
        ["Undergraduate (B.Tech / MBBS / B.Sc / B.Com / BA)"]
    )
    assert ok is True
    assert score == 25.0


def test_stream_match_engineering():
    score, str_list, cons = match_stream_indian(
        "Engineering & Tech",
        ["Engineering & Tech", "Computer Science"]
    )
    assert score >= 19.0


def test_percentage_match():
    score, str_list, cons, ok = match_percentage_indian(78.5, 60.0)
    assert ok is True
    assert score == 20.0


def test_percentage_below():
    score, str_list, cons, ok = match_percentage_indian(45.0, 60.0)
    assert ok is False
    assert score == 0.0


def test_income_match():
    # Student income 2.0 Lakhs, limit 8.0 Lakhs
    score, str_list, cons, ok = match_income_indian(200000.0, 800000.0)
    assert ok is True
    assert score >= 12.0


def test_income_exceeds():
    # Student income 9.0 Lakhs, limit 8.0 Lakhs
    score, str_list, cons, ok = match_income_indian(900000.0, 800000.0)
    assert ok is False
    assert score == 0.0


def test_domicile_match():
    score, str_list, cons, ok = match_domicile_indian("Maharashtra", ["Maharashtra"])
    assert ok is True
    assert score == 10.0


def test_domicile_incompatible():
    score, str_list, cons, ok = match_domicile_indian("Delhi", ["Maharashtra"])
    assert ok is False
    assert score == 0.0


def test_gender_quota_girls_only(sample_indian_scholarships):
    sch = sample_indian_scholarships[2]  # AICTE Pragati
    
    # Female student
    student_f = StudentProfile(
        education_level="Undergraduate",
        major="Engineering & Tech",
        percentage=80.0,
        gender="Female"
    )
    score_f, str_f, cons_f, ok_f = match_social_category_and_gender(student_f, sch)
    assert ok_f is True

    # Male student
    student_m = StudentProfile(
        education_level="Undergraduate",
        major="Engineering & Tech",
        percentage=80.0,
        gender="Male"
    )
    score_m, str_m, cons_m, ok_m = match_social_category_and_gender(student_m, sch)
    assert ok_m is False


def test_matcher_full_evaluation(sample_indian_scholarships):
    matcher = ScholarshipMatcher(sample_indian_scholarships)
    student = StudentProfile(
        education_level="Undergraduate",
        major="Engineering & Tech",
        percentage=85.0,
        state_domicile="Maharashtra",
        annual_family_income=200000.0,
        social_category="General",
        gender="Female"
    )
    results = matcher.match_student(student, eligible_only=True)
    assert len(results) == 3
    for r in results:
        assert r.match_score >= 80
        assert r.is_eligible is True
