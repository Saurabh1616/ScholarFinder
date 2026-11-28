"""
ScholarFinder Data Models - Indian Scholarship Ecosystem
Defines structures tailored for Indian scholarships:
- Currency: Indian Rupees (₹)
- Education levels: Class 10/12, Diploma, UG, PG, PhD/Doctoral
- Indian criteria: Family income brackets (Lakhs/annum), Categories (SC/ST/OBC/EWS/General/Minority), State Domiciles, CGPA/Percentage.
"""

from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any
from datetime import datetime, date, timezone


@dataclass
class Scholarship:
    id: str
    title: str
    provider: str
    amount: float  # Amount in INR (₹)
    amount_display: str  # e.g., "₹2,00,000 over 4 years" or "₹75,000/month"
    renewable: bool
    deadline: str  # YYYY-MM-DD
    education_levels: List[str]  # e.g., ["Undergraduate (B.Tech/MBBS/B.Sc)", "Class 12"]
    majors: List[str]  # e.g., ["Engineering & Tech", "All Streams"]
    min_percentage: float = 50.0  # Percentage or CGPA * 10
    max_annual_income: float = 0.0  # 0 means no income cap, e.g. 250000 (₹2.5 Lakhs)
    locations: List[str] = field(default_factory=lambda: ["All India"])  # State Domicile
    social_categories: List[str] = field(default_factory=lambda: ["All Categories"])  # General, OBC, SC, ST, EWS, Minority
    gender_preference: str = "All"  # "All", "Girls Only", "Specially Abled"
    portal_type: str = "Corporate CSR"  # "Central Government (NSP)", "State Government", "Corporate CSR", "Private Trust"
    financial_need: str = "Considered"  # "Required", "Considered", "Not Required"
    description: str = ""
    requirements: List[str] = field(default_factory=list)
    application_url: str = ""
    verified: bool = True
    is_partner_sponsored: bool = False
    partner_name: Optional[str] = None
    featured: bool = False
    is_upcoming: bool = False  # If scheme is upcoming for next academic cycle
    tags: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        try:
            deadline_date = datetime.strptime(self.deadline, "%Y-%m-%d").date()
            today = date.today()
            data["days_remaining"] = (deadline_date - today).days
            data["is_expired"] = (deadline_date < today)
        except (ValueError, TypeError):
            data["days_remaining"] = None
            data["is_expired"] = False
        return data


@dataclass
class StudentProfile:
    education_level: str  # "Class 10", "Class 12", "Diploma / Polytechnic", "Undergraduate", "Postgraduate", "PhD / Doctoral"
    major: str  # "Engineering & Tech", "Computer Science", "Medical / MBBS", "Commerce & Management", "Basic Sciences", "Arts & Humanities", "All Streams"
    percentage: float = 75.0  # 0 to 100 or CGPA converted
    state_domicile: str = "All India"  # "Maharashtra", "Uttar Pradesh", "Delhi", "Karnataka", "Tamil Nadu", etc.
    annual_family_income: float = 300000.0  # In INR (₹)
    social_category: str = "General"  # "General", "OBC", "SC", "ST", "EWS", "Minority"
    gender: str = "Any"  # "Female", "Male", "Other"
    is_specially_abled: bool = False
    is_single_girl_child: bool = False
    target_award_min: float = 0.0

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StudentProfile":
        # Convert CGPA to percentage if passed as < 10
        raw_score = float(data.get("percentage", data.get("gpa", 75.0)))
        if raw_score <= 10.0:
            percentage = round(raw_score * 9.5, 1)  # CBSE standard CGPA to percentage conversion
        else:
            percentage = raw_score

        return cls(
            education_level=data.get("education_level", "Undergraduate"),
            major=data.get("major", "All Streams"),
            percentage=percentage,
            state_domicile=data.get("state_domicile", data.get("state", "All India")),
            annual_family_income=float(data.get("annual_family_income", data.get("income", 300000.0))),
            social_category=data.get("social_category", "General"),
            gender=data.get("gender", "Any"),
            is_specially_abled=bool(data.get("is_specially_abled", False)),
            is_single_girl_child=bool(data.get("is_single_girl_child", False)),
            target_award_min=float(data.get("target_award_min", 0.0))
        )


@dataclass
class MatchBreakdown:
    education_score: float = 0.0      # max 25
    major_score: float = 0.0          # max 20
    academic_score: float = 0.0       # max 20 (Percentage / Cutoff)
    income_score: float = 0.0         # max 15 (Family Income limit check)
    domicile_score: float = 0.0       # max 10 (State Domicile)
    category_score: float = 0.0       # max 10 (Social Category / Gender Quota)
    deadline_score: float = 0.0       # max 5
    total_score: float = 0.0          # normalized 0-100
    strengths: List[str] = field(default_factory=list)
    considerations: List[str] = field(default_factory=list)


@dataclass
class MatchResult:
    scholarship: Scholarship
    match_score: int
    is_eligible: bool
    breakdown: MatchBreakdown

    def to_dict(self) -> Dict[str, Any]:
        return {
            "scholarship": self.scholarship.to_dict(),
            "match_score": self.match_score,
            "is_eligible": self.is_eligible,
            "breakdown": asdict(self.breakdown)
        }


@dataclass
class PartnerInquiry:
    institution_name: str
    contact_name: str
    contact_email: str
    institution_type: str  # "Private University", "Deemed University", "Corporate CSR Trust", "State College", "Philanthropic Foundation"
    partnership_tier: str  # "CSR Verified Partner (₹1.5 Lakhs/yr)", "Talent Pipeline Sponsor (₹5 Lakhs/yr)", "Endowment Co-Design (₹15 Lakhs+/yr)"
    estimated_scholarship_budget: str
    state_location: str = "All India"
    message: str = ""
    submitted_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass
class SyncLog:
    sync_id: int
    synced_at: str
    source_name: str
    schemes_added: int
    schemes_updated: int
    status: str
    message: str
