"""
ScholarFinder Package
Scholarship Discovery and Intelligent Matching Platform
"""

from .models import Scholarship, StudentProfile, MatchResult, MatchBreakdown, PartnerInquiry
from .matcher import ScholarshipMatcher
from .database import (
    init_db,
    get_all_scholarships,
    get_scholarship_by_id,
    add_partner_inquiry,
    get_partner_inquiries,
    add_scholarship
)

__version__ = "1.0.0"
