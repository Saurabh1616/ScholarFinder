"""
ScholarFinder Database & Repository
Handles SQLite persistence for scholarships, institutional partner submissions, and statistics.
"""

import sqlite3
import json
import os
from typing import List, Optional, Dict, Any
from .models import Scholarship, PartnerInquiry

DB_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "scholarfinder.db")
SEED_JSON_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "scholarships.json")


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
    conn = get_db_connection()
    cursor = conn.cursor()

    # Scholarships table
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
        min_gpa REAL DEFAULT 0.0,
        locations TEXT NOT NULL,
        citizenship_requirements TEXT NOT NULL,
        financial_need TEXT NOT NULL,
        demographics TEXT NOT NULL,
        description TEXT NOT NULL,
        requirements TEXT NOT NULL,
        application_url TEXT NOT NULL,
        verified INTEGER DEFAULT 1,
        is_partner_sponsored INTEGER DEFAULT 0,
        partner_name TEXT,
        featured INTEGER DEFAULT 0,
        tags TEXT NOT NULL
    )
    """)

    # Partner inquiries table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS partner_inquiries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        institution_name TEXT NOT NULL,
        contact_name TEXT NOT NULL,
        contact_email TEXT NOT NULL,
        institution_type TEXT NOT NULL,
        partnership_tier TEXT NOT NULL,
        estimated_scholarship_budget TEXT NOT NULL,
        message TEXT,
        submitted_at TEXT NOT NULL
    )
    """)

    conn.commit()

    # Seed scholarships if empty
    cursor.execute("SELECT COUNT(*) as count FROM scholarships")
    count = cursor.fetchone()["count"]
    if count == 0 and os.path.exists(SEED_JSON_PATH):
        with open(SEED_JSON_PATH, "r", encoding="utf-8") as f:
            scholarships_data = json.load(f)

        for item in scholarships_data:
            cursor.execute("""
            INSERT INTO scholarships (
                id, title, provider, amount, amount_display, renewable, deadline,
                education_levels, majors, min_gpa, locations, citizenship_requirements,
                financial_need, demographics, description, requirements, application_url,
                verified, is_partner_sponsored, partner_name, featured, tags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                item["id"],
                item["title"],
                item["provider"],
                item["amount"],
                item["amount_display"],
                1 if item.get("renewable") else 0,
                item["deadline"],
                json.dumps(item.get("education_levels", [])),
                json.dumps(item.get("majors", [])),
                item.get("min_gpa", 0.0),
                json.dumps(item.get("locations", ["Any"])),
                json.dumps(item.get("citizenship_requirements", ["Any"])),
                item.get("financial_need", "Not Required"),
                json.dumps(item.get("demographics", [])),
                item.get("description", ""),
                json.dumps(item.get("requirements", [])),
                item.get("application_url", ""),
                1 if item.get("verified", True) else 0,
                1 if item.get("is_partner_sponsored", False) else 0,
                item.get("partner_name"),
                1 if item.get("featured", False) else 0,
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
        min_gpa=row["min_gpa"],
        locations=json.loads(row["locations"]),
        citizenship_requirements=json.loads(row["citizenship_requirements"]),
        financial_need=row["financial_need"],
        demographics=json.loads(row["demographics"]),
        description=row["description"],
        requirements=json.loads(row["requirements"]),
        application_url=row["application_url"],
        verified=bool(row["verified"]),
        is_partner_sponsored=bool(row["is_partner_sponsored"]),
        partner_name=row["partner_name"],
        featured=bool(row["featured"]),
        tags=json.loads(row["tags"])
    )


def get_all_scholarships() -> List[Scholarship]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scholarships ORDER BY featured DESC, amount DESC")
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
        partnership_tier, estimated_scholarship_budget, message, submitted_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        inquiry.institution_name,
        inquiry.contact_name,
        inquiry.contact_email,
        inquiry.institution_type,
        inquiry.partnership_tier,
        inquiry.estimated_scholarship_budget,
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
        education_levels, majors, min_gpa, locations, citizenship_requirements,
        financial_need, demographics, description, requirements, application_url,
        verified, is_partner_sponsored, partner_name, featured, tags
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
        scholarship.min_gpa,
        json.dumps(scholarship.locations),
        json.dumps(scholarship.citizenship_requirements),
        scholarship.financial_need,
        json.dumps(scholarship.demographics),
        scholarship.description,
        json.dumps(scholarship.requirements),
        scholarship.application_url,
        1 if scholarship.verified else 0,
        1 if scholarship.is_partner_sponsored else 0,
        scholarship.partner_name,
        1 if scholarship.featured else 0,
        json.dumps(scholarship.tags)
    ))
    conn.commit()
    conn.close()
    return True
