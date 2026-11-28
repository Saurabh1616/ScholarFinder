"""
ScholarFinder Data Models
Defines data structures for Scholarships, Student Profiles, Matching Results, and Institutional Partnerships.
"""

from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any
from datetime import datetime, date, timezone


@dataclass
class Scholarship:
    id: str
    title: str
    provider: str
    amount: float
    amount_display: str
    renewable: bool
    deadline: str  # YYYY-MM-DD
    education_levels: List[str]  # e.g., ["High School Senior", "Undergraduate", "Graduate"]
    majors: List[str]  # e.g., ["Computer Science", "Engineering", "All Majors"]
    min_gpa: float = 0.0
    locations: List[str] = field(default_factory=lambda: ["Any"])
    citizenship_requirements: List[str] = field(default_factory=lambda: ["Any"])
    financial_need: str = "Not Required"  # "Required", "Considered", "Not Required"
    demographics: List[str] = field(default_factory=list)  # e.g., ["First Generation", "Women in STEM", "Minority"]
    description: str = ""
    requirements: List[str] = field(default_factory=list)
    application_url: str = ""
    verified: bool = True
    is_partner_sponsored: bool = False
    partner_name: Optional[str] = None
    featured: bool = False
    tags: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        # Calculate days until deadline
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
    education_level: str  # "High School Senior", "Undergraduate Freshman", "Undergraduate", "Graduate", "Doctoral"
    major: str  # e.g., "Computer Science", "Biology", "Business", "Undeclared"
    gpa: float = 3.0
    country: str = "United States"
    state: str = ""
    citizenship: str = "US Citizen"  # "US Citizen", "Permanent Resident", "DACA Eligible", "International"
    financial_need: bool = False
    first_generation: bool = False
    demographics: List[str] = field(default_factory=list)  # ["Women in STEM", "Minority", "Veteran", "Disability"]
    min_award_target: float = 0.0

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StudentProfile":
        return cls(
            education_level=data.get("education_level", "Undergraduate"),
            major=data.get("major", "All Majors"),
            gpa=float(data.get("gpa", 3.0)),
            country=data.get("country", "United States"),
            state=data.get("state", ""),
            citizenship=data.get("citizenship", "US Citizen"),
            financial_need=bool(data.get("financial_need", False)),
            first_generation=bool(data.get("first_generation", False)),
            demographics=list(data.get("demographics", [])),
            min_award_target=float(data.get("min_award_target", 0.0))
        )


@dataclass
class MatchBreakdown:
    education_score: float = 0.0  # max 25
    major_score: float = 0.0      # max 25
    gpa_score: float = 0.0        # max 20
    location_score: float = 0.0   # max 15
    need_score: float = 0.0       # max 10
    demographic_score: float = 0.0 # max 15
    deadline_score: float = 0.0   # max 5
    total_score: float = 0.0      # normalized to 100
    strengths: List[str] = field(default_factory=list)
    considerations: List[str] = field(default_factory=list)


@dataclass
class MatchResult:
    scholarship: Scholarship
    match_score: int  # 0 to 100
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
    institution_type: str  # "University", "Corporate Foundation", "Non-Profit", "Private Donor"
    partnership_tier: str  # "Verified Partner", "Talent Pipeline Sponsor", "Custom Program Co-Design"
    estimated_scholarship_budget: str
    message: str
    submitted_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
