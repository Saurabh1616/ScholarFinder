"""
ScholarFinder - Main Application & REST API
Web platform matching students with scholarships based on eligibility, education, location, and deadlines.
Sustained by institutional partnerships while keeping scholarship discovery 100% free for students.
"""

import os
import json
import csv
import io
from datetime import datetime, date, timezone
from flask import (
    Flask, render_template, request, jsonify, redirect, url_for,
    abort, Response, make_response
)
from scholarfinder import (
    init_db,
    get_all_scholarships,
    get_scholarship_by_id,
    add_partner_inquiry,
    get_partner_inquiries,
    add_scholarship,
    Scholarship,
    StudentProfile,
    ScholarshipMatcher,
    PartnerInquiry
)
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# Initialize database on startup
with app.app_context():
    init_db()


# -------------------------------------------------------------
# HELPER FUNCTIONS
# -------------------------------------------------------------

def calculate_stats():
    scholarships = get_all_scholarships()
    total_awards = len(scholarships)
    total_funding = sum(s.amount for s in scholarships)
    partners = len([s for s in scholarships if s.is_partner_sponsored])
    
    today = date.today()
    expiring_soon = 0
    for s in scholarships:
        try:
            d = datetime.strptime(s.deadline, "%Y-%m-%d").date()
            if 0 <= (d - today).days <= 45:
                expiring_soon += 1
        except Exception:
            pass

    return {
        "total_scholarships": total_awards,
        "total_funding": total_funding,
        "total_funding_formatted": f"${total_funding:,.0f}+",
        "institutional_partners": max(partners, 14),
        "expiring_soon_count": expiring_soon,
        "average_award": int(total_funding / total_awards) if total_awards else 0
    }


# -------------------------------------------------------------
# WEB PAGE ROUTES
# -------------------------------------------------------------

@app.route("/")
def index():
    stats = calculate_stats()
    all_scholarships = [s.to_dict() for s in get_all_scholarships()]
    featured = [s for s in all_scholarships if s.get("featured")][:6]
    return render_template("index.html", stats=stats, featured=featured, scholarships=all_scholarships)


@app.route("/match")
def match_page():
    return render_template("match.html")


@app.route("/scholarship/<scholarship_id>")
def scholarship_detail(scholarship_id):
    sch = get_scholarship_by_id(scholarship_id)
    if not sch:
        abort(404, description="Scholarship not found")
    
    # Related scholarships (matching similar major or level)
    all_schs = get_all_scholarships()
    related = [
        s.to_dict() for s in all_schs 
        if s.id != sch.id and (
            any(m in s.majors for m in sch.majors) or
            any(e in s.education_levels for e in sch.education_levels)
        )
    ][:4]
    
    return render_template("scholarship_detail.html", scholarship=sch.to_dict(), related=related)


@app.route("/tracker")
def tracker_page():
    return render_template("tracker.html")


@app.route("/partners")
def partners_page():
    stats = calculate_stats()
    return render_template("partners.html", stats=stats)


@app.route("/partner-portal")
def partner_portal():
    stats = calculate_stats()
    inquiries = get_partner_inquiries()
    scholarships = [s.to_dict() for s in get_all_scholarships() if s.is_partner_sponsored]
    return render_template("partner_portal.html", stats=stats, inquiries=inquiries, partner_scholarships=scholarships)


@app.route("/about")
def about_page():
    stats = calculate_stats()
    return render_template("about.html", stats=stats)


# -------------------------------------------------------------
# RESTFUL JSON API ROUTES
# -------------------------------------------------------------

@app.route("/api/scholarships", methods=["GET"])
def api_get_scholarships():
    """
    Search and filter scholarships:
    ?q=query&education_level=...&major=...&min_gpa=...&renewable=...&need=...&location=...&sort=...
    """
    scholarships = get_all_scholarships()
    
    query = request.args.get("q", "").strip().lower()
    edu_level = request.args.get("education_level", "").strip()
    major = request.args.get("major", "").strip().lower()
    min_amount = float(request.args.get("min_amount", 0))
    renewable_str = request.args.get("renewable", "").strip().lower()
    need_filter = request.args.get("need", "").strip().lower()
    location_filter = request.args.get("location", "").strip().lower()
    partner_only = request.args.get("partner_only", "").strip().lower() == "true"
    sort_by = request.args.get("sort", "featured")  # "featured", "amount_desc", "deadline_asc", "title_asc"

    filtered = []
    for s in scholarships:
        # Keyword search
        if query:
            searchable = f"{s.title} {s.provider} {s.description} {' '.join(s.tags)} {' '.join(s.majors)} {' '.join(s.demographics)}".lower()
            if query not in searchable:
                continue

        # Education level
        if edu_level and edu_level != "All":
            norm_edus = [e.lower() for e in s.education_levels]
            if "all" not in norm_edus and "all levels" not in norm_edus and edu_level.lower() not in norm_edus:
                # partial matching
                if not any(edu_level.lower() in e for e in norm_edus):
                    continue

        # Major
        if major and major != "all":
            norm_majors = [m.lower() for m in s.majors]
            if "all majors" not in norm_majors and major not in norm_majors:
                if not any(major in m for m in norm_majors):
                    continue

        # Min amount
        if min_amount > 0 and s.amount < min_amount:
            continue

        # Renewable
        if renewable_str == "true" and not s.renewable:
            continue

        # Need
        if need_filter == "required" and s.financial_need != "Required":
            continue
        elif need_filter == "none" and s.financial_need == "Required":
            continue

        # Location
        if location_filter and location_filter != "all":
            norm_locs = [l.lower() for l in s.locations]
            if "any" not in norm_locs and location_filter not in norm_locs:
                if not any(location_filter in l for l in norm_locs):
                    continue

        # Partner only
        if partner_only and not s.is_partner_sponsored:
            continue

        filtered.append(s)

    # Sorting
    if sort_by == "amount_desc":
        filtered.sort(key=lambda s: -s.amount)
    elif sort_by == "deadline_asc":
        filtered.sort(key=lambda s: s.deadline)
    elif sort_by == "title_asc":
        filtered.sort(key=lambda s: s.title.lower())
    else:  # featured / default
        filtered.sort(key=lambda s: (-int(s.featured), -int(s.is_partner_sponsored), -s.amount))

    return jsonify({
        "success": True,
        "count": len(filtered),
        "scholarships": [s.to_dict() for s in filtered]
    })


@app.route("/api/scholarships/<scholarship_id>", methods=["GET"])
def api_get_scholarship_by_id(scholarship_id):
    sch = get_scholarship_by_id(scholarship_id)
    if not sch:
        return jsonify({"success": False, "error": "Scholarship not found"}), 404
    return jsonify({"success": True, "scholarship": sch.to_dict()})


@app.route("/api/match", methods=["POST"])
def api_match_student():
    """
    Accepts student profile JSON:
    {
        "education_level": "Undergraduate",
        "major": "Computer Science",
        "gpa": 3.7,
        "country": "United States",
        "state": "California",
        "citizenship": "US Citizen",
        "financial_need": true,
        "first_generation": true,
        "demographics": ["Women in STEM"],
        "min_award_target": 5000,
        "eligible_only": true,
        "sort_by": "score"
    }
    """
    data = request.get_json() or {}
    student = StudentProfile.from_dict(data)
    
    scholarships = get_all_scholarships()
    matcher = ScholarshipMatcher(scholarships)

    eligible_only = bool(data.get("eligible_only", False))
    min_score = int(data.get("min_score", 0))
    sort_by = data.get("sort_by", "score")

    matches = matcher.match_student(
        student=student,
        min_score=min_score,
        eligible_only=eligible_only,
        sort_by=sort_by
    )

    # Calculate summary metrics for the student match
    total_potential_aid = sum(m.scholarship.amount for m in matches if m.is_eligible)
    top_matches_count = len([m for m in matches if m.match_score >= 80])

    return jsonify({
        "success": True,
        "total_matched": len(matches),
        "eligible_count": len([m for m in matches if m.is_eligible]),
        "top_matches_count": top_matches_count,
        "total_potential_funding": total_potential_aid,
        "total_potential_funding_formatted": f"${total_potential_aid:,.0f}",
        "matches": [m.to_dict() for m in matches]
    })


@app.route("/api/stats", methods=["GET"])
def api_get_stats():
    return jsonify({"success": True, "stats": calculate_stats()})


@app.route("/api/partners/inquire", methods=["POST"])
def api_partner_inquire():
    """
    Handles Institutional Partnership leads:
    universities, corporate donors, scholarship funds.
    """
    data = request.get_json() or {}
    
    institution_name = data.get("institution_name", "").strip()
    contact_name = data.get("contact_name", "").strip()
    contact_email = data.get("contact_email", "").strip()
    
    if not institution_name or not contact_name or not contact_email:
        return jsonify({
            "success": False,
            "error": "Institution name, contact name, and contact email are required."
        }), 400

    inquiry = PartnerInquiry(
        institution_name=institution_name,
        contact_name=contact_name,
        contact_email=contact_email,
        institution_type=data.get("institution_type", "University"),
        partnership_tier=data.get("partnership_tier", "Verified Partner"),
        estimated_scholarship_budget=data.get("estimated_scholarship_budget", "$10,000 - $50,000"),
        message=data.get("message", "")
    )

    inquiry_id = add_partner_inquiry(inquiry)

    return jsonify({
        "success": True,
        "message": "Partnership inquiry successfully submitted. Our team will contact you within 24 hours.",
        "inquiry_id": inquiry_id
    }), 201


@app.route("/api/partners/scholarships", methods=["POST"])
def api_partner_submit_scholarship():
    """
    Allow institutional partners to submit or sponsor a new scholarship listing.
    """
    data = request.get_json() or {}
    title = data.get("title", "").strip()
    provider = data.get("provider", "").strip()
    amount = float(data.get("amount", 1000))
    deadline = data.get("deadline", "2027-06-30")

    if not title or not provider:
        return jsonify({"success": False, "error": "Title and provider are required"}), 400

    slug = title.lower().replace(" ", "-").replace("'", "").replace("&", "and")[:40]
    import random
    unique_id = f"{slug}-{random.randint(100, 999)}"

    sch = Scholarship(
        id=unique_id,
        title=title,
        provider=provider,
        amount=amount,
        amount_display=data.get("amount_display", f"${amount:,.0f}"),
        renewable=bool(data.get("renewable", False)),
        deadline=deadline,
        education_levels=data.get("education_levels", ["Undergraduate"]),
        majors=data.get("majors", ["All Majors"]),
        min_gpa=float(data.get("min_gpa", 0.0)),
        locations=data.get("locations", ["Any"]),
        citizenship_requirements=data.get("citizenship_requirements", ["Any"]),
        financial_need=data.get("financial_need", "Not Required"),
        demographics=data.get("demographics", ["General"]),
        description=data.get("description", ""),
        requirements=data.get("requirements", ["Application Form", "Transcripts"]),
        application_url=data.get("application_url", "https://scholarfinder.org"),
        verified=True,
        is_partner_sponsored=True,
        partner_name=provider,
        featured=bool(data.get("featured", False)),
        tags=data.get("tags", ["Partner Sponsored"])
    )

    add_scholarship(sch)

    return jsonify({
        "success": True,
        "message": "Partner scholarship listing created successfully.",
        "scholarship": sch.to_dict()
    }), 201


@app.route("/api/export/scholarships", methods=["GET"])
def api_export_scholarships():
    """
    Export current catalog as CSV or JSON for students / advisors.
    """
    fmt = request.args.get("format", "json").lower()
    scholarships = get_all_scholarships()

    if fmt == "csv":
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "ID", "Title", "Provider", "Amount", "Display Amount", "Renewable",
            "Deadline", "Min GPA", "Education Levels", "Majors", "Financial Need",
            "Partner Sponsored", "Application URL"
        ])
        for s in scholarships:
            writer.writerow([
                s.id, s.title, s.provider, s.amount, s.amount_display, s.renewable,
                s.deadline, s.min_gpa, "; ".join(s.education_levels), "; ".join(s.majors),
                s.financial_need, s.is_partner_sponsored, s.application_url
            ])
        response = make_response(output.getvalue())
        response.headers["Content-Disposition"] = "attachment; filename=scholarfinder_catalog.csv"
        response.headers["Content-Type"] = "text/csv; charset=utf-8"
        return response

    return jsonify([s.to_dict() for s in scholarships])


@app.route("/api/health")
def api_health():
    return jsonify({
        "status": "healthy",
        "service": "ScholarFinder",
        "timestamp": datetime.now(timezone.utc).isoformat()
    })


# -------------------------------------------------------------
# ERROR HANDLERS
# -------------------------------------------------------------

@app.errorhandler(404)
def not_found_error(error):
    if request.path.startswith("/api/"):
        return jsonify({"success": False, "error": "Not found"}), 404
    return render_template("404.html", error=error), 404


@app.errorhandler(500)
def internal_error(error):
    if request.path.startswith("/api/"):
        return jsonify({"success": False, "error": "Internal server error"}), 500
    return render_template("500.html", error=error), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
