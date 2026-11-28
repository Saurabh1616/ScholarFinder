"""
ScholarFinder Matching Engine
Evaluates student profiles against scholarships based on:
- Education level
- Major / Academic field
- GPA & Academic cutoffs
- Location & Citizenship
- Financial Need & Demographics
- Deadline urgency
"""

from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, date
from .models import Scholarship, StudentProfile, MatchResult, MatchBreakdown

# Synonym and category groups for intelligent field matching
STEM_MAJORS = {
    "computer science", "software engineering", "computer engineering", "data science",
    "information technology", "artificial intelligence", "cybersecurity", "engineering",
    "mechanical engineering", "electrical engineering", "biomedical engineering",
    "civil engineering", "mathematics", "applied mathematics", "physics", "chemistry",
    "biology", "biotechnology", "natural sciences", "stem"
}

HEALTH_MAJORS = {
    "nursing", "medicine", "pre-med", "public health", "pharmacy", "dentistry",
    "health sciences", "nurse practitioner", "physical therapy", "healthcare"
}

BUSINESS_MAJORS = {
    "business", "business administration", "finance", "accounting", "marketing",
    "economics", "management", "entrepreneurship", "supply chain"
}

HUMANITIES_ARTS = {
    "arts", "fine arts", "graphic design", "film", "music", "literature", "history",
    "philosophy", "journalism", "communications", "languages", "social sciences",
    "political science", "psychology", "sociology", "law"
}


def normalize_str(s: str) -> str:
    return s.strip().lower() if s else ""


def match_majors(student_major: str, scholarship_majors: List[str]) -> Tuple[float, List[str], List[str]]:
    """
    Scores major alignment (max 25 pts).
    Returns (score, strengths, considerations).
    """
    s_major = normalize_str(student_major)
    norm_sch_majors = [normalize_str(m) for m in scholarship_majors]

    if not s_major or s_major == "undeclared" or "all majors" in norm_sch_majors:
        return 18.0, ["Open to all fields of study"], []

    # Exact or substring match
    for sch_m in norm_sch_majors:
        if s_major == sch_m or s_major in sch_m or sch_m in s_major:
            return 25.0, [f"Direct major match: {student_major}"], []

    # Check STEM group
    if s_major in STEM_MAJORS and any(m in STEM_MAJORS or m == "stem" or "engineer" in m for m in norm_sch_majors):
        return 22.0, [f"Qualifies under STEM discipline group"], []

    # Check Health group
    if s_major in HEALTH_MAJORS and any(m in HEALTH_MAJORS for m in norm_sch_majors):
        return 22.0, [f"Qualifies under Healthcare / Nursing group"], []

    # Check Business group
    if s_major in BUSINESS_MAJORS and any(m in BUSINESS_MAJORS for m in norm_sch_majors):
        return 20.0, [f"Qualifies under Business / Economics group"], []

    # Check Humanities / Arts
    if s_major in HUMANITIES_ARTS and any(m in HUMANITIES_ARTS for m in norm_sch_majors):
        return 20.0, [f"Qualifies under Arts & Humanities group"], []

    # Disparate field
    return 0.0, [], [f"Major requirement specified: {', '.join(scholarship_majors[:2])}"]


def match_education(student_edu: str, scholarship_edus: List[str]) -> Tuple[float, List[str], List[str], bool]:
    """
    Scores education level (max 25 pts).
    Returns (score, strengths, considerations, is_compatible).
    """
    s_edu = normalize_str(student_edu)
    norm_edus = [normalize_str(e) for e in scholarship_edus]

    if "all levels" in norm_edus or "all" in norm_edus:
        return 25.0, ["Eligible for all academic levels"], [], True

    # Exact match
    for sch_e in norm_edus:
        if s_edu == sch_e or s_edu in sch_e or sch_e in s_edu:
            return 25.0, [f"Education level matched: {student_edu}"], [], True

    # Undergrad / College overlap
    if "undergrad" in s_edu and any("undergrad" in e or "college" in e for e in norm_edus):
        return 23.0, [f"Undergraduate level match"], [], True

    # High school senior applying for college
    if "high school senior" in s_edu and any("high school" in e for e in norm_edus):
        return 25.0, [f"Targeted for graduating high school seniors"], [], True

    # Graduate / Doctoral overlap
    if ("grad" in s_edu or "master" in s_edu or "doc" in s_edu or "phd" in s_edu) and any("grad" in e or "doc" in e for e in norm_edus):
        return 23.0, [f"Graduate / postgraduate qualification matched"], [], True

    # Community college transfer
    if "community college" in s_edu and any("community" in e or "transfer" in e or "undergrad" in e for e in norm_edus):
        return 24.0, [f"Eligible for community college students"], [], True

    return 0.0, [], [f"Target education level: {', '.join(scholarship_edus)}"], False


def match_gpa(student_gpa: float, min_gpa: float) -> Tuple[float, List[str], List[str], bool]:
    """
    Scores academic GPA criteria (max 20 pts).
    Returns (score, strengths, considerations, gpa_eligible).
    """
    if min_gpa <= 0.0:
        return 20.0, ["No minimum GPA requirement (holistic evaluation)"], [], True

    diff = student_gpa - min_gpa

    if diff >= 0.5:
        return 20.0, [f"GPA of {student_gpa:.2f} strongly exceeds minimum ({min_gpa:.2f})"], [], True
    elif diff >= 0.0:
        return 18.0, [f"GPA of {student_gpa:.2f} meets minimum ({min_gpa:.2f})"], [], True
    elif diff >= -0.2:
        return 8.0, [], [f"GPA ({student_gpa:.2f}) is slightly below requested {min_gpa:.2f}"], False
    else:
        return 0.0, [], [f"Minimum GPA requirement is {min_gpa:.2f} (current: {student_gpa:.2f})"], False


def match_location_and_citizenship(
    student: StudentProfile,
    scholarship: Scholarship
) -> Tuple[float, List[str], List[str], bool]:
    """
    Scores Location and Citizenship requirements (max 15 pts).
    Returns (score, strengths, considerations, is_eligible).
    """
    norm_locs = [normalize_str(loc) for loc in scholarship.locations]
    norm_citizenships = [normalize_str(c) for c in scholarship.citizenship_requirements]

    score = 0.0
    strengths = []
    considerations = []
    loc_ok = True
    cit_ok = True

    # Location check
    s_state = normalize_str(student.state)
    s_country = normalize_str(student.country)

    if "any" in norm_locs or "international" in norm_locs or "global" in norm_locs:
        score += 8.0
        strengths.append("Open across all regions & states")
    elif s_state and any(s_state == l for l in norm_locs):
        score += 8.0
        strengths.append(f"State residency match: {student.state}")
    elif s_country and any(s_country in l for l in norm_locs):
        score += 7.0
        strengths.append(f"National eligibility: {student.country}")
    elif any(l in ["united states", "usa", "us"] for l in norm_locs) and s_country in ["united states", "usa", "us"]:
        score += 7.0
        strengths.append("Eligible for US students")
    else:
        loc_ok = False
        considerations.append(f"Region specific to: {', '.join(scholarship.locations)}")

    # Citizenship check
    s_cit = normalize_str(student.citizenship)

    if "any" in norm_citizenships:
        score += 7.0
        strengths.append("Open to all citizenships & visa statuses")
    elif s_cit and any(s_cit in c or c in s_cit for c in norm_citizenships):
        score += 7.0
        strengths.append(f"Citizenship criteria met: {student.citizenship}")
    elif "daca" in s_cit and any("daca" in c for c in norm_citizenships):
        score += 7.0
        strengths.append("DACA / Undocumented student eligible")
    elif "permanent resident" in s_cit and any("permanent resident" in c for c in norm_citizenships):
        score += 7.0
        strengths.append("Permanent resident eligible")
    else:
        # Check if citizen requirement is strict
        cit_ok = False
        considerations.append(f"Citizenship requirement: {', '.join(scholarship.citizenship_requirements)}")

    return score, strengths, considerations, (loc_ok and cit_ok)


def match_need_and_demographics(
    student: StudentProfile,
    scholarship: Scholarship
) -> Tuple[float, List[str], List[str]]:
    """
    Scores financial need & demographics alignment (max 15 pts).
    """
    score = 0.0
    strengths = []
    considerations = []

    # Financial Need (max 8 pts)
    sch_need = scholarship.financial_need.lower()
    if sch_need == "required":
        if student.financial_need:
            score += 8.0
            strengths.append("Financial need alignment (+need priority)")
        else:
            considerations.append("Demonstrated financial need required (FAFSA/SAI)")
    elif sch_need == "considered":
        if student.financial_need:
            score += 7.0
            strengths.append("Financial need considered favorably")
        else:
            score += 5.0
    else:  # Not Required
        score += 6.0
        strengths.append("Merit-based / No financial need requirement")

    # Demographics & Diversity (max 7 pts)
    sch_demos = [normalize_str(d) for d in scholarship.demographics]
    student_demos = [normalize_str(d) for d in student.demographics]

    if student.first_generation:
        student_demos.append("first generation")

    matched_demos = []
    for sd in student_demos:
        for sch_d in sch_demos:
            if sd in sch_d or sch_d in sd:
                matched_demos.append(sch_d)
                break

    if matched_demos:
        score += min(7.0, len(matched_demos) * 3.5)
        strengths.append(f"Background match: {', '.join(set(matched_demos))}")
    elif "general" in sch_demos or not sch_demos:
        score += 4.0

    return min(15.0, score), strengths, considerations


def match_deadline_urgency(scholarship: Scholarship) -> Tuple[float, List[str], List[str]]:
    """
    Scores deadline actionability (max 5 pts).
    """
    try:
        deadline_date = datetime.strptime(scholarship.deadline, "%Y-%m-%d").date()
        days_left = (deadline_date - date.today()).days

        if days_left < 0:
            return 0.0, [], [f"Deadline passed on {scholarship.deadline} (closed)"]
        elif days_left <= 14:
            return 3.0, [f"Expiring soon: {days_left} days left"], ["Urgent deadline"]
        elif days_left <= 60:
            return 5.0, [f"Optimal application window: {days_left} days remaining"], []
        else:
            return 4.0, [f"Deadline: {scholarship.deadline} ({days_left} days left)"], []
    except (ValueError, TypeError):
        return 3.0, ["Ongoing / rolling deadline"], []


class ScholarshipMatcher:
    """Core matching engine."""

    def __init__(self, scholarships: List[Scholarship]):
        self.scholarships = scholarships

    def evaluate(self, student: StudentProfile, scholarship: Scholarship) -> MatchResult:
        edu_score, edu_str, edu_cons, edu_ok = match_education(student.education_level, scholarship.education_levels)
        major_score, major_str, major_cons = match_majors(student.major, scholarship.majors)
        gpa_score, gpa_str, gpa_cons, gpa_ok = match_gpa(student.gpa, scholarship.min_gpa)
        loc_score, loc_str, loc_cons, loc_ok = match_location_and_citizenship(student, scholarship)
        need_score, need_str, need_cons = match_need_and_demographics(student, scholarship)
        deadline_score, deadline_str, deadline_cons = match_deadline_urgency(scholarship)

        total_score = edu_score + major_score + gpa_score + loc_score + need_score + deadline_score
        normalized_score = min(100, max(0, int(round(total_score))))

        all_strengths = edu_str + major_str + gpa_str + loc_str + need_str + deadline_str
        all_cons = edu_cons + major_cons + gpa_cons + loc_cons + need_cons + deadline_cons

        # Eligibility threshold
        # If hard requirements (education, gpa, location/citizenship) are broken, mark is_eligible as False
        is_eligible = edu_ok and gpa_ok and loc_ok and (normalized_score >= 40)

        breakdown = MatchBreakdown(
            education_score=round(edu_score, 1),
            major_score=round(major_score, 1),
            gpa_score=round(gpa_score, 1),
            location_score=round(loc_score, 1),
            need_score=round(need_score, 1),
            demographic_score=need_score,  # combined need & demographic
            deadline_score=round(deadline_score, 1),
            total_score=normalized_score,
            strengths=all_strengths,
            considerations=all_cons
        )

        return MatchResult(
            scholarship=scholarship,
            match_score=normalized_score,
            is_eligible=is_eligible,
            breakdown=breakdown
        )

    def match_student(
        self,
        student: StudentProfile,
        min_score: int = 0,
        eligible_only: bool = False,
        sort_by: str = "score",  # "score", "deadline", "amount", "title"
        limit: Optional[int] = None
    ) -> List[MatchResult]:
        results = [self.evaluate(student, s) for s in self.scholarships]

        if eligible_only:
            results = [r for r in results if r.is_eligible]

        if min_score > 0:
            results = [r for r in results if r.match_score >= min_score]

        # Sorting
        if sort_by == "score":
            results.sort(key=lambda r: (-r.match_score, r.scholarship.deadline))
        elif sort_by == "deadline":
            results.sort(key=lambda r: r.scholarship.deadline)
        elif sort_by == "amount":
            results.sort(key=lambda r: -r.scholarship.amount)
        elif sort_by == "title":
            results.sort(key=lambda r: r.scholarship.title.lower())

        if limit:
            results = results[:limit]

        return results
