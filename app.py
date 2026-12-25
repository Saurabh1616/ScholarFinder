"""
ScholarFinder India - Main Application & Live Sync REST API
Free scholarship discovery and matching platform for Indian students.
Supports Central Govt (NSP), State DBT Portals, and Corporate CSR Foundations.
Sustained by institutional university and CSR compliance partnerships.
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
    sync_latest_indian_scholarships,
    get_last_sync_info,
    Scholarship,
    StudentProfile,
    ScholarshipMatcher,
    PartnerInquiry
)
from config import Config

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
    static_url_path="/static"
)
app.config.from_object(Config)

# Initialize database on startup with Indian schema and seed
with app.app_context():
    init_db(force_reseed=False)


# -------------------------------------------------------------
# INDIAN CURRENCY & STATS HELPERS
# -------------------------------------------------------------

def format_inr(amount: float) -> str:
    """Formats numeric amount to Indian Rupee (INR) representation with Lakhs/Crores."""
    if amount >= 10000000:
        return f"₹{amount / 10000000:.2f} Crores"
    elif amount >= 100000:
        return f"₹{amount / 100000:.2f} Lakhs"
    else:
        return f"₹{amount:,.0f}"


def calculate_stats():
    scholarships = get_all_scholarships()
    total_awards = len(scholarships)
    total_funding = sum(s.amount for s in scholarships)
    partners = len([s for s in scholarships if s.is_partner_sponsored])
    upcoming_count = len([s for s in scholarships if s.is_upcoming])
    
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
        "total_funding_formatted": format_inr(total_funding),
        "institutional_partners": max(partners, 18),
        "expiring_soon_count": expiring_soon,
        "upcoming_count": upcoming_count,
        "average_award_formatted": format_inr(total_funding / total_awards if total_awards else 0)
    }


# -------------------------------------------------------------
# WEB PAGE ROUTES
# -------------------------------------------------------------

@app.route("/")
def index():
    stats = calculate_stats()
    all_scholarships = [s.to_dict() for s in get_all_scholarships()]
    featured = [s for s in all_scholarships if s.get("featured")][:6]
    sync_info = get_last_sync_info()
    return render_template(
        "index.html",
        stats=stats,
        featured=featured,
        scholarships=all_scholarships,
        sync_info=sync_info
    )


@app.route("/match")
def match_page():
    return render_template("match.html")


@app.route("/scholarship/<scholarship_id>")
def scholarship_detail(scholarship_id):
    sch = get_scholarship_by_id(scholarship_id)
    if not sch:
        abort(404, description="Scholarship not found")
    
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
    sync_info = get_last_sync_info()
    return render_template(
        "partner_portal.html",
        stats=stats,
        inquiries=inquiries,
        partner_scholarships=scholarships,
        sync_info=sync_info
    )


@app.route("/about")
def about_page():
    stats = calculate_stats()
    return render_template("about.html", stats=stats)


# -------------------------------------------------------------
# SEARCH ENGINE & AI CRAWLER FILES
# -------------------------------------------------------------

@app.route("/robots.txt")
def robots_txt():
    body = f"User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: {app.config['SITE_URL']}/sitemap.xml\n"
    return Response(body, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap_xml():
    paths = [url_for(name) for name in ("index", "match_page", "partners_page", "about_page")]
    paths += [url_for("scholarship_detail", scholarship_id=s.id) for s in get_all_scholarships()]
    return Response(render_template("sitemap.xml", paths=paths), mimetype="application/xml")


@app.route("/llms.txt")
def llms_txt():
    body = render_template("llms.txt", scholarships=get_all_scholarships())
    return Response(body, mimetype="text/plain")


# -------------------------------------------------------------
# RESTFUL JSON API ROUTES
# -------------------------------------------------------------

@app.route("/api/scholarships", methods=["GET"])
def api_get_scholarships():
    """
    Search and filter Indian scholarships with parameters:
    q, education_level, major, state_domicile, portal_type, min_percentage, max_income, upcoming
    """
    scholarships = get_all_scholarships()
    
    query = request.args.get("q", "").strip().lower()
    edu_level = request.args.get("education_level", "").strip()
    major = request.args.get("major", "").strip().lower()
    domicile = request.args.get("state_domicile", "").strip().lower()
    portal_type = request.args.get("portal_type", "").strip()
    social_cat = request.args.get("social_category", "").strip().lower()
    upcoming_only = request.args.get("upcoming_only", "").strip().lower() == "true"
    partner_only = request.args.get("partner_only", "").strip().lower() == "true"
    sort_by = request.args.get("sort", "featured")

    filtered = []
    for s in scholarships:
        # Search query
        if query:
            searchable = f"{s.title} {s.provider} {s.description} {' '.join(s.tags)} {' '.join(s.majors)} {' '.join(s.locations)} {s.portal_type}".lower()
            if query not in searchable:
                continue

        # Education level
        if edu_level and edu_level != "All":
            norm_edus = [e.lower() for e in s.education_levels]
            if "all" not in norm_edus and not any(edu_level.lower() in e for e in norm_edus):
                continue

        # Major / Stream
        if major and major != "all":
            norm_majors = [m.lower() for m in s.majors]
            if "all streams" not in norm_majors and not any(major in m for m in norm_majors):
                continue

        # State Domicile
        if domicile and domicile != "all india" and domicile != "all":
            norm_locs = [l.lower() for l in s.locations]
            if "all india" not in norm_locs and not any(domicile in l for l in norm_locs):
                continue

        # Portal Type (Central / State / CSR / Trust)
        if portal_type and portal_type != "All":
            if portal_type.lower() not in s.portal_type.lower():
                continue

        # Social Category
        if social_cat and social_cat != "all":
            norm_cats = [c.lower() for c in s.social_categories]
            if "all categories" not in norm_cats and social_cat not in norm_cats:
                continue

        # Upcoming Only
        if upcoming_only and not s.is_upcoming:
            continue

        # Partner Only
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
    else:
        filtered.sort(key=lambda s: (-int(s.featured), -int(s.is_upcoming), -s.amount))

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

    total_potential_aid = sum(m.scholarship.amount for m in matches if m.is_eligible)
    top_matches_count = len([m for m in matches if m.match_score >= 80])

    return jsonify({
        "success": True,
        "total_matched": len(matches),
        "eligible_count": len([m for m in matches if m.is_eligible]),
        "top_matches_count": top_matches_count,
        "total_potential_funding": total_potential_aid,
        "total_potential_funding_formatted": format_inr(total_potential_aid),
        "matches": [m.to_dict() for m in matches]
    })


@app.route("/api/sync/scholarships", methods=["POST"])
def api_sync_scholarships():
    """
    Live sync endpoint: triggers auto-update of new and upcoming scholarships
    from Central Government (NSP), State Portals, and Corporate CSR registries.
    """
    try:
        result = sync_latest_indian_scholarships()
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/sync/status", methods=["GET"])
def api_sync_status():
    """Returns the latest sync details and live registry status."""
    return jsonify({
        "success": True,
        "sync_info": get_last_sync_info(),
        "total_active_scholarships": len(get_all_scholarships())
    })


@app.route("/api/stats", methods=["GET"])
def api_get_stats():
    return jsonify({"success": True, "stats": calculate_stats()})


@app.route("/api/partners/inquire", methods=["POST"])
def api_partner_inquire():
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
        institution_type=data.get("institution_type", "Private University"),
        partnership_tier=data.get("partnership_tier", "CSR Verified Partner (₹1.5 Lakhs/yr)"),
        estimated_scholarship_budget=data.get("estimated_scholarship_budget", "₹10 Lakhs - ₹50 Lakhs"),
        state_location=data.get("state_location", "All India"),
        message=data.get("message", "")
    )

    inquiry_id = add_partner_inquiry(inquiry)

    return jsonify({
        "success": True,
        "message": "Partnership inquiry submitted successfully. Our institutional relations team will contact you within 24 hours.",
        "inquiry_id": inquiry_id
    }), 201


@app.route("/api/partners/scholarships", methods=["POST"])
def api_partner_submit_scholarship():
    data = request.get_json() or {}
    title = data.get("title", "").strip()
    provider = data.get("provider", "").strip()
    amount = float(data.get("amount", 25000))
    deadline = data.get("deadline", "2027-04-30")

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
        amount_display=data.get("amount_display", format_inr(amount)),
        renewable=bool(data.get("renewable", True)),
        deadline=deadline,
        education_levels=data.get("education_levels", ["Undergraduate (B.Tech / MBBS / B.Sc / B.Com / BA)"]),
        majors=data.get("majors", ["All Streams"]),
        min_percentage=float(data.get("min_percentage", 60.0)),
        max_annual_income=float(data.get("max_annual_income", 600000.0)),
        locations=data.get("locations", ["All India"]),
        social_categories=data.get("social_categories", ["All Categories"]),
        gender_preference=data.get("gender_preference", "All"),
        portal_type=data.get("portal_type", "Corporate CSR"),
        financial_need=data.get("financial_need", "Considered"),
        description=data.get("description", ""),
        requirements=data.get("requirements", ["Marksheet", "Admission Proof", "Income Certificate"]),
        application_url=data.get("application_url", "https://scholarfinder.in"),
        verified=True,
        is_partner_sponsored=True,
        partner_name=provider,
        featured=bool(data.get("featured", False)),
        is_upcoming=bool(data.get("is_upcoming", True)),
        tags=data.get("tags", ["Corporate CSR", "Verified Partner"])
    )

    add_scholarship(sch)

    return jsonify({
        "success": True,
        "message": "Scholarship opportunity registered successfully.",
        "scholarship": sch.to_dict()
    }), 201


@app.route("/api/export/scholarships", methods=["GET"])
def api_export_scholarships():
    fmt = request.args.get("format", "json").lower()
    scholarships = get_all_scholarships()

    if fmt == "csv":
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "ID", "Title", "Provider", "Amount (INR)", "Display Amount", "Renewable",
            "Deadline", "Min Percentage", "Max Family Income (INR)", "Portal Type",
            "Domicile / Locations", "Education Levels", "Majors", "Application URL"
        ])
        for s in scholarships:
            writer.writerow([
                s.id, s.title, s.provider, s.amount, s.amount_display, s.renewable,
                s.deadline, s.min_percentage, s.max_annual_income, s.portal_type,
                "; ".join(s.locations), "; ".join(s.education_levels), "; ".join(s.majors),
                s.application_url
            ])
        response = make_response(output.getvalue())
        response.headers["Content-Disposition"] = "attachment; filename=scholarfinder_india_catalog.csv"
        response.headers["Content-Type"] = "text/csv; charset=utf-8"
        return response

    return jsonify([s.to_dict() for s in scholarships])


@app.route("/api/health")
def api_health():
    return jsonify({
        "status": "healthy",
        "service": "ScholarFinder India",
        "currency": "INR (₹)",
        "timestamp": datetime.now(timezone.utc).isoformat()
    })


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
