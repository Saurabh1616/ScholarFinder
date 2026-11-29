"""
ScholarFinder Database & Repository - Indian Ecosystem
Handles SQLite persistence with automatic Serverless / Vercel /tmp support.
"""

import sqlite3
import json
import os
from typing import List, Optional, Dict, Any
from .models import Scholarship, PartnerInquiry

SEED_JSON_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "scholarships.json")


def get_db_path() -> str:
    """Returns the writable database path, using /tmp in Vercel/serverless environments."""
    if os.environ.get("VERCEL") or os.environ.get("AWS_LAMBDA_FUNCTION_NAME"):
        tmp_dir = "/tmp" if os.name != "nt" else os.environ.get("TEMP", os.environ.get("TMP", "C:\\temp"))
        return os.path.join(tmp_dir, "scholarfinder.db")
    
    local_data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    try:
        os.makedirs(local_data_dir, exist_ok=True)
        test_file = os.path.join(local_data_dir, ".write_test")
        with open(test_file, "w") as f:
            f.write("1")
        os.remove(test_file)
        return os.path.join(local_data_dir, "scholarfinder.db")
    except (OSError, IOError, PermissionError):
        tmp_dir = "/tmp" if os.name != "nt" else os.environ.get("TEMP", os.environ.get("TMP", "C:\\temp"))
        return os.path.join(tmp_dir, "scholarfinder.db")


def get_db_connection() -> sqlite3.Connection:
    db_file = get_db_path()
    os.makedirs(os.path.dirname(db_file), exist_ok=True)
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(force_reseed: bool = False):
    db_file = get_db_path()
    os.makedirs(os.path.dirname(db_file), exist_ok=True)
    conn = get_db_connection()
    cursor = conn.cursor()

    if force_reseed:
        cursor.execute("DROP TABLE IF EXISTS scholarships")
        cursor.execute("DROP TABLE IF EXISTS partner_inquiries")
        cursor.execute("DROP TABLE IF EXISTS sync_logs")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS scholarships (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        provider TEXT NOT NULL,
        amount REAL NOT NULL,
        amount_display TEXT NOT NULL,
        renewable INTEGER NOT NULL,
        deadline TEXT NOT NULL,
        education_levels TEXT NOT NULL,
        majors TEXT NOT NULL,
        min_percentage REAL DEFAULT 50.0,
        max_annual_income REAL DEFAULT 0.0,
        locations TEXT NOT NULL,
        social_categories TEXT NOT NULL,
        gender_preference TEXT DEFAULT 'All',
        portal_type TEXT DEFAULT 'Corporate CSR',
        financial_need TEXT NOT NULL,
        description TEXT NOT NULL,
        requirements TEXT NOT NULL,
        application_url TEXT NOT NULL,
        verified INTEGER DEFAULT 1,
        is_partner_sponsored INTEGER DEFAULT 0,
        partner_name TEXT,
        featured INTEGER DEFAULT 0,
        is_upcoming INTEGER DEFAULT 0,
        tags TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS partner_inquiries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        institution_name TEXT NOT NULL,
        contact_name TEXT NOT NULL,
        contact_email TEXT NOT NULL,
        institution_type TEXT NOT NULL,
        partnership_tier TEXT NOT NULL,
        estimated_scholarship_budget TEXT NOT NULL,
        state_location TEXT DEFAULT 'All India',
        message TEXT,
        submitted_at TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sync_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        synced_at TEXT NOT NULL,
        source_name TEXT NOT NULL,
        schemes_added INTEGER NOT NULL,
        schemes_updated INTEGER NOT NULL,
        status TEXT NOT NULL,
        message TEXT NOT NULL
    )
    """)

    conn.commit()

    # Seed scholarships from data/scholarships.json if empty or reseeded
    cursor.execute("SELECT COUNT(*) as count FROM scholarships")
    count = cursor.fetchone()["count"]
    if (count == 0 or force_reseed) and os.path.exists(SEED_JSON_PATH):
        with open(SEED_JSON_PATH, "r", encoding="utf-8") as f:
            scholarships_data = json.load(f)

        for item in scholarships_data:
            cursor.execute("""
            INSERT OR REPLACE INTO scholarships (
                id, title, provider, amount, amount_display, renewable, deadline,
                education_levels, majors, min_percentage, max_annual_income, locations,
                social_categories, gender_preference, portal_type, financial_need,
                description, requirements, application_url, verified, is_partner_sponsored,
                partner_name, featured, is_upcoming, tags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                item["id"],
                item["title"],
                item["provider"],
                item["amount"],
                item["amount_display"],
                1 if item.get("renewable") else 0,
                item["deadline"],
                json.dumps(item.get("education_levels", ["Undergraduate"])),
                json.dumps(item.get("majors", ["All Streams"])),
                item.get("min_percentage", 50.0),
                item.get("max_annual_income", 0.0),
                json.dumps(item.get("locations", ["All India"])),
                json.dumps(item.get("social_categories", ["All Categories"])),
                item.get("gender_preference", "All"),
                item.get("portal_type", "Corporate CSR"),
                item.get("financial_need", "Considered"),
                item.get("description", ""),
                json.dumps(item.get("requirements", [])),
                item.get("application_url", ""),
                1 if item.get("verified", True) else 0,
                1 if item.get("is_partner_sponsored", False) else 0,
                item.get("partner_name"),
                1 if item.get("featured", False) else 0,
                1 if item.get("is_upcoming", False) else 0,
                json.dumps(item.get("tags", []))
            ))

        conn.commit()
    conn.close()


def row_to_scholarship(row: sqlite3.Row) -> Scholarship:
    return Scholarship(
        id=row["id"],
        title=row["title"],
        provider=row["provider"],
        amount=row["amount"],
        amount_display=row["amount_display"],
        renewable=bool(row["renewable"]),
        deadline=row["deadline"],
        education_levels=json.loads(row["education_levels"]),
        majors=json.loads(row["majors"]),
        min_percentage=row["min_percentage"],
        max_annual_income=row["max_annual_income"],
        locations=json.loads(row["locations"]),
        social_categories=json.loads(row["social_categories"]),
        gender_preference=row["gender_preference"],
        portal_type=row["portal_type"],
        financial_need=row["financial_need"],
        description=row["description"],
        requirements=json.loads(row["requirements"]),
        application_url=row["application_url"],
        verified=bool(row["verified"]),
        is_partner_sponsored=bool(row["is_partner_sponsored"]),
        partner_name=row["partner_name"],
        featured=bool(row["featured"]),
        is_upcoming=bool(row["is_upcoming"]),
        tags=json.loads(row["tags"])
    )


def get_all_scholarships() -> List[Scholarship]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scholarships ORDER BY featured DESC, is_upcoming DESC, amount DESC")
    rows = cursor.fetchall()
    conn.close()
    return [row_to_scholarship(r) for r in rows]


def get_scholarship_by_id(sch_id: str) -> Optional[Scholarship]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scholarships WHERE id = ?", (sch_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return row_to_scholarship(row)
    return None


def add_partner_inquiry(inquiry: PartnerInquiry) -> int:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO partner_inquiries (
        institution_name, contact_name, contact_email, institution_type,
        partnership_tier, estimated_scholarship_budget, state_location, message, submitted_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        inquiry.institution_name,
        inquiry.contact_name,
        inquiry.contact_email,
        inquiry.institution_type,
        inquiry.partnership_tier,
        inquiry.estimated_scholarship_budget,
        inquiry.state_location,
        inquiry.message,
        inquiry.submitted_at
    ))
    inquiry_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return inquiry_id


def get_partner_inquiries() -> List[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM partner_inquiries ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_scholarship(scholarship: Scholarship) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT OR REPLACE INTO scholarships (
        id, title, provider, amount, amount_display, renewable, deadline,
        education_levels, majors, min_percentage, max_annual_income, locations,
        social_categories, gender_preference, portal_type, financial_need,
        description, requirements, application_url, verified, is_partner_sponsored,
        partner_name, featured, is_upcoming, tags
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        scholarship.id,
        scholarship.title,
        scholarship.provider,
        scholarship.amount,
        scholarship.amount_display,
        1 if scholarship.renewable else 0,
        scholarship.deadline,
        json.dumps(scholarship.education_levels),
        json.dumps(scholarship.majors),
        scholarship.min_percentage,
        scholarship.max_annual_income,
        json.dumps(scholarship.locations),
        json.dumps(scholarship.social_categories),
        scholarship.gender_preference,
        scholarship.portal_type,
        scholarship.financial_need,
        scholarship.description,
        json.dumps(scholarship.requirements),
        scholarship.application_url,
        1 if scholarship.verified else 0,
        1 if scholarship.is_partner_sponsored else 0,
        scholarship.partner_name,
        1 if scholarship.featured else 0,
        1 if scholarship.is_upcoming else 0,
        json.dumps(scholarship.tags)
    ))
    conn.commit()
    conn.close()
    return True
