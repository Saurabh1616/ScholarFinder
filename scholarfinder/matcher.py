"""
ScholarFinder Indian Matching Engine
Evaluates student profiles against Indian scholarships based on:
- Education level (Class 10/12, Diploma/Polytechnic, UG, PG, PhD)
- Stream / Discipline (Engineering, Medicine, Commerce, Arts, Science, Law)
- Academic Percentage / CGPA Cutoffs
- Annual Family Income (Lakhs per annum limits)
- State Domicile (All India vs Specific State Schemes)
- Social Category (General, OBC, SC, ST, EWS, Minority)
- Gender & Affirmative Criteria (Girls Only, Specially Abled)
- Deadlines & Actionability
"""

from typing import List, Tuple
from datetime import datetime, date
from .models import Scholarship, StudentProfile, MatchResult, MatchBreakdown


def normalize(s: str) -> str:
    return s.strip().lower() if s else ""


def match_education_indian(student_edu: str, scholarship_edus: List[str]) -> Tuple[float, List[str], List[str], bool]:
    s_edu = normalize(student_edu)
    sch_edus = [normalize(e) for e in scholarship_edus]

    if "all" in sch_edus or "all streams" in sch_edus:
        return 25.0, ["Open to all education levels"], [], True

    for se in sch_edus:
        if s_edu in se or se in s_edu:
            return 25.0, [f"Education level matched: {student_edu}"], [], True

    # Undergrad match
    if "undergrad" in s_edu and any("undergrad" in e or "b.tech" in e or "mbbs" in e or "b.sc" in e for e in sch_edus):
        return 25.0, ["Undergraduate degree eligibility matched"], [], True

    # Postgrad match
    if ("postgrad" in s_edu or "master" in s_edu or "m.tech" in s_edu or "mba" in s_edu) and any("postgrad" in e or "master" in e for e in sch_edus):
        return 25.0, ["Postgraduate degree eligibility matched"], [], True

    # Diploma / Polytechnic
    if ("diploma" in s_edu or "polytechnic" in s_edu) and any("diploma" in e or "polytechnic" in e for e in sch_edus):
        return 25.0, ["Polytechnic / Diploma qualification matched"], [], True

    # School levels
    if "class 12" in s_edu and any("class 12" in e or "higher secondary" in e for e in sch_edus):
        return 25.0, ["Class 12 / Higher Secondary matched"], [], True

    if "class 10" in s_edu and any("class 10" in e for e in sch_edus):
        return 25.0, ["Class 10 / Secondary matched"], [], True

    # PhD
    if ("phd" in s_edu or "doctoral" in s_edu) and any("phd" in e or "doctoral" in e for e in sch_edus):
        return 25.0, ["PhD / Research Fellowship matched"], [], True

    return 0.0, [], [f"Intended for: {', '.join(scholarship_edus[:2])}"], False


def match_stream_indian(student_major: str, scholarship_majors: List[str]) -> Tuple[float, List[str], List[str]]:
    s_m = normalize(student_major)
    sch_m = [normalize(m) for m in scholarship_majors]

    if "all streams" in sch_m or "all majors" in sch_m or not s_m or s_m == "all streams":
        return 20.0, ["Open across all academic streams"], []

    for sm in sch_m:
        if s_m in sm or sm in s_m:
            return 20.0, [f"Stream matched: {student_major}"], []

    # Engineering / Tech
    if any(k in s_m for k in ["engineer", "computer", "tech", "ai", "data"]) and any("engineer" in m or "tech" in m or "computer" in m for m in sch_m):
        return 19.0, ["Qualifies under Engineering & Technology discipline"], []

    # Medicine / Healthcare
    if any(k in s_m for k in ["medic", "mbbs", "nurs", "pharm", "dent"]) and any("medic" in m or "nurs" in m for m in sch_m):
        return 19.0, ["Qualifies under Medical & Healthcare discipline"], []

    # Basic Sciences
    if any(k in s_m for k in ["scien", "physic", "chem", "bio", "math"]) and any("scien" in m or "math" in m for m in sch_m):
        return 19.0, ["Qualifies under Pure & Applied Sciences"], []

    # Commerce / Management
    if any(k in s_m for k in ["commerc", "b.com", "manage", "mba", "bba", "finan", "econ"]) and any("commerc" in m or "manage" in m for m in sch_m):
        return 18.0, ["Qualifies under Commerce & Management discipline"], []

    # Arts / Humanities / Law
    if any(k in s_m for k in ["art", "humanit", "law", "ba", "llb", "social"]) and any("art" in m or "humanit" in m or "law" in m for m in sch_m):
        return 18.0, ["Qualifies under Arts, Humanities & Law"], []

    return 0.0, [], [f"Stream specified: {', '.join(scholarship_majors[:2])}"]


def match_percentage_indian(student_pct: float, min_pct: float) -> Tuple[float, List[str], List[str], bool]:
    if min_pct <= 0.0:
        return 20.0, ["No minimum percentage cutoff"], [], True

    diff = student_pct - min_pct
    if diff >= 10.0:
        return 20.0, [f"Score of {student_pct:.1f}% comfortably exceeds cutoff ({min_pct:.1f}%)"], [], True
    elif diff >= 0.0:
        return 18.0, [f"Score of {student_pct:.1f}% satisfies cutoff ({min_pct:.1f}%)"], [], True
    elif diff >= -3.0:
        return 7.0, [], [f"Borderline percentage: {student_pct:.1f}% (required {min_pct:.1f}%)"], False
    else:
        return 0.0, [], [f"Cutoff is {min_pct:.1f}% (current: {student_pct:.1f}%)"], False


def match_income_indian(student_income: float, max_income: float) -> Tuple[float, List[str], List[str], bool]:
    """
    Checks Indian family income limits (in INR).
    """
    if max_income <= 0.0:
        return 15.0, ["No family income cap (Merit-based)"], [], True

    if student_income <= max_income:
        in_lakhs = max_income / 100000.0
        student_lakhs = student_income / 100000.0
        bonus = 3.0 if student_income <= 250000.0 else 0.0
        return min(15.0, 12.0 + bonus), [f"Annual family income (₹{student_lakhs:.1f}L) within ₹{in_lakhs:.1f}L limit"], [], True
    else:
        in_lakhs = max_income / 100000.0
        student_lakhs = student_income / 100000.0
        return 0.0, [], [f"Exceeds annual income limit of ₹{in_lakhs:.1f} Lakhs (current: ₹{student_lakhs:.1f}L)"], False


def match_domicile_indian(student_domicile: str, scholarship_locs: List[str]) -> Tuple[float, List[str], List[str], bool]:
    s_d = normalize(student_domicile)
    sch_l = [normalize(l) for l in scholarship_locs]

    if "all india" in sch_l or "all" in sch_l or s_d == "all india" or not s_d:
        return 10.0, ["All-India national eligibility"], [], True

    for loc in sch_l:
        if s_d in loc or loc in s_d:
            return 10.0, [f"State domicile confirmed: {student_domicile}"], [], True

    return 0.0, [], [f"Restricted to domicile: {', '.join(scholarship_locs)}"], False


def match_social_category_and_gender(student: StudentProfile, scholarship: Scholarship) -> Tuple[float, List[str], List[str], bool]:
    score = 0.0
    strengths = []
    cons = []
    ok = True

    # Gender check (e.g. Pragati, Kotak Kanya, Infosys STEM Stars, Santoor)
    g_pref = scholarship.gender_preference.lower()
    s_gen = student.gender.lower()

    if g_pref == "all":
        score += 5.0
    elif g_pref == "girls only":
        if s_gen in ["female", "girl", "woman"]:
            score += 5.0
            strengths.append("Exclusive girl child / women scholarship opportunity")
        elif s_gen == "any":
            score += 4.0
        else:
            ok = False
            cons.append("Reserved exclusively for female students")
    elif g_pref == "specially abled":
        if student.is_specially_abled:
            score += 5.0
            strengths.append("Specially abled (PwD) quota matched")
        else:
            ok = False
            cons.append("Reserved for specially abled (PwD 40%+ disability) applicants")

    # Category check (SC, ST, OBC, General, EWS, Minority)
    sch_cats = [normalize(c) for c in scholarship.social_categories]
    s_cat = normalize(student.social_category)

    if "all categories" in sch_cats:
        score += 5.0
    elif s_cat in sch_cats or any(s_cat in c for c in sch_cats):
        score += 5.0
        strengths.append(f"Category reservation matched: {student.social_category}")
    else:
        ok = False
        cons.append(f"Reserved for {', '.join(scholarship.social_categories)} categories")

    return min(10.0, score), strengths, cons, ok


def match_deadline_urgency_indian(scholarship: Scholarship) -> Tuple[float, List[str], List[str]]:
    try:
        deadline_date = datetime.strptime(scholarship.deadline, "%Y-%m-%d").date()
        days_left = (deadline_date - date.today()).days

        if days_left < 0:
            return 0.0, [], [f"Applications closed on {scholarship.deadline}"]
        elif days_left <= 15:
            return 3.0, [f"Closing soon: {days_left} days left"], ["Urgent deadline"]
        elif days_left <= 60:
            return 5.0, [f"Active application window: {days_left} days remaining"], []
        else:
            return 4.0, [f"Deadline: {scholarship.deadline} ({days_left} days left)"], []
    except (ValueError, TypeError):
        return 3.0, ["Ongoing / Rolling scheme"], []


class ScholarshipMatcher:
    """Core matching engine for Indian scholarships."""

    def __init__(self, scholarships: List[Scholarship]):
        self.scholarships = scholarships

    def evaluate(self, student: StudentProfile, scholarship: Scholarship) -> MatchResult:
        edu_score, edu_str, edu_cons, edu_ok = match_education_indian(student.education_level, scholarship.education_levels)
        stream_score, stream_str, stream_cons = match_stream_indian(student.major, scholarship.majors)
        pct_score, pct_str, pct_cons, pct_ok = match_percentage_indian(student.percentage, scholarship.min_percentage)
        inc_score, inc_str, inc_cons, inc_ok = match_income_indian(student.annual_family_income, scholarship.max_annual_income)
        dom_score, dom_str, dom_cons, dom_ok = match_domicile_indian(student.state_domicile, scholarship.locations)
        cat_score, cat_str, cat_cons, cat_ok = match_social_category_and_gender(student, scholarship)
        dead_score, dead_str, dead_cons = match_deadline_urgency_indian(scholarship)

        total_score = edu_score + stream_score + pct_score + inc_score + dom_score + cat_score + dead_score
        normalized_score = min(100, max(0, int(round(total_score))))

        all_strengths = edu_str + stream_str + pct_str + inc_str + dom_str + cat_str + dead_str
        all_cons = edu_cons + stream_cons + pct_cons + inc_cons + dom_cons + cat_cons + dead_cons

        # Hard criteria check for eligibility
        is_eligible = edu_ok and pct_ok and inc_ok and dom_ok and cat_ok and (normalized_score >= 45)

        breakdown = MatchBreakdown(
            education_score=round(edu_score, 1),
            major_score=round(stream_score, 1),
            academic_score=round(pct_score, 1),
            income_score=round(inc_score, 1),
            domicile_score=round(dom_score, 1),
            category_score=round(cat_score, 1),
            deadline_score=round(dead_score, 1),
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
        sort_by: str = "score",
        limit: int = None
    ) -> List[MatchResult]:
        results = [self.evaluate(student, s) for s in self.scholarships]

        if eligible_only:
            results = [r for r in results if r.is_eligible]

        if min_score > 0:
            results = [r for r in results if r.match_score >= min_score]

        if sort_by == "score":
            results.sort(key=lambda r: (-r.match_score, r.scholarship.deadline))
        elif sort_by == "amount":
            results.sort(key=lambda r: -r.scholarship.amount)
        elif sort_by == "deadline":
            results.sort(key=lambda r: r.scholarship.deadline)
        elif sort_by == "title":
            results.sort(key=lambda r: r.scholarship.title.lower())

        if limit:
            results = results[:limit]

        return results
