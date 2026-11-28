"""
ScholarFinder Package - India Scholarship Ecosystem
"""

from .models import (
    Scholarship,
    StudentProfile,
    MatchResult,
    MatchBreakdown,
    PartnerInquiry,
    SyncLog
)
from .matcher import ScholarshipMatcher
from .database import (
    init_db,
    get_all_scholarships,
    get_scholarship_by_id,
    add_partner_inquiry,
    get_partner_inquiries,
    add_scholarship
)
from .updater import (
    sync_latest_indian_scholarships,
    get_last_sync_info,
    LIVE_INDIAN_SCHOLARSHIP_FEED
)

__version__ = "2.0.0"
