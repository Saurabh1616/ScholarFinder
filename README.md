# ScholarFinder India – All-India Scholarship Discovery & Live Matching Engine

ScholarFinder India is an open-source web application and intelligent matching engine designed to connect Indian students with current and upcoming scholarships in **Indian Rupees (₹)** across Central Government portals (NSP), State Government DBT schemes, and Corporate CSR foundations.

---

## Key Principles & Mission

1. **100% Free for All Indian Students**: Scholarship discovery, board score eligibility checks, and matching are free forever with zero paywalls, zero subscription tiers, and no ads.
2. **Indian Rupee (₹) Native**: All awards, grant calculations, and budget metrics are calculated in Indian Rupees (₹ / Lakhs / Crores).
3. **Automated Live Sync Engine**: Actively tracks and ingests new and upcoming schemes across Central Government (NSP), State DBT portals (MahaDBT, SSP Karnataka, SVMCM West Bengal, UP Scholarship, MYSY Gujarat, MMVY MP), and Corporate CSR trusts (Reliance Foundation, Tata Trusts, Infosys Foundation, Kotak, HDFC Parivartan, ONGC, L'Oréal).
4. **Sustainable CSR & Institutional Revenue**: Sustained ethically via corporate partnerships under Section 135 of the Indian Companies Act 2013 (CSR education funding) and private/deemed university talent pipeline sponsorships.
5. **Privacy Pledge**: Student contact information is strictly protected and never sold to coaching institutes, education agents, or student loan brokers.

---

## Key Features

- **Multi-Factor Indian Matching Algorithm**: Evaluates:
  - **Education Level**: Class 10, Class 12, Diploma / Polytechnic, Undergraduate (B.Tech / MBBS / B.Sc / B.Com / BA), Postgraduate (M.Tech / MBA / M.Sc), PhD / Doctoral.
  - **Academic Cutoffs**: Board percentage or CGPA (automatic CGPA to percentage mapping).
  - **Annual Family Income**: Verifies family income ceilings (e.g. < ₹2.5 Lakhs, < ₹6.0 Lakhs, < ₹8.0 Lakhs EWS limit).
  - **State Domicile**: Supports All-India national grants as well as specific state-restricted schemes across all 28 States and 8 UTs.
  - **Social Reservation & Affirmative Quotas**: General, OBC, SC, ST, EWS, Minority, Specially Abled (PwD), and Single Girl Child scholarships.
- **60-Second Match Wizard**: Fast profile questionnaire generating match scores (0–100%) and transparent eligibility factor breakdowns.
- **Live Sync & Auto-Update Engine**: One-click and automated feed ingestion pulling fresh opportunities and marking newly announced schemes.
- **Application Tracker**: Kanban dashboard (*Saved*, *In Progress*, *Submitted*, *Awarded / DBT*) with local persistence, CSV export, and calendar (.ics) deadline integration.
- **Institutional Partner Operations Center**: Portal for corporate CSR heads and university deans to review applicant pipeline demographics, submit grants, and monitor live registry syncs.
- **RESTful API**: Comprehensive API endpoints for search, filtering, profile scoring, and live scheme ingestion.

---

## Directory Overview

```text
ScholarFinder/
├── app.py                     # Flask application server and REST endpoints
├── config.py                  # Application configuration
├── data/
│   ├── scholarships.json      # Verified Indian scholarships dataset (Central, State, CSR)
│   └── scholarfinder.db       # SQLite local database
├── scholarfinder/
│   ├── __init__.py
│   ├── database.py            # SQLite database schema, persistence, and sync logs
│   ├── matcher.py             # Weighted Indian multi-criteria matching engine
│   ├── models.py              # Data structures tailored for Indian criteria
│   └── updater.py             # Live India Scholarship Sync Engine
├── static/
│   ├── css/styles.css         # Responsive styling and glassmorphism design
│   ├── images/logo.svg        # Application branding
│   └── js/
│       ├── app.js             # Directory filtering and quick-view modal
│       ├── matcher.js         # Match wizard client interactions
│       └── tracker.js         # Application tracker with CSV & ICS calendar export
├── templates/
│   ├── base.html              # Base template with live sync trigger & header
│   ├── index.html             # All-India scholarship directory & live feed banner
│   ├── match.html             # 60-second Indian match wizard
│   ├── scholarship_detail.html# Detailed scheme checklist & document requirements
│   ├── tracker.html           # Indian student application kanban board
│   ├── partners.html          # CSR Section 135 & University partnership model
│   ├── partner_portal.html    # Partner operations center & listing submission
│   ├── about.html             # All-India charter and student pledge
│   ├── 404.html               # Not found error template
│   └── 500.html               # Server error template
├── tests/
│   ├── conftest.py            # Pytest configuration
│   ├── test_api.py            # REST API & Live Sync integration tests
│   ├── test_matcher.py        # Indian matching engine unit tests
│   └── test_models.py         # Persistence and model tests
├── .github/workflows/ci.yml   # GitHub Actions CI pipeline
├── Dockerfile                 # Production Docker image
├── docker-compose.yml         # Container compose setup
└── requirements.txt           # Dependencies
```

---

## Quickstart

### Prerequisites

* Python 3.10+
* Git

### Installation

```bash
# Clone the repository
git clone https://github.com/Saurabh1616/ScholarFinder.git
cd ScholarFinder

# Install dependencies
pip install -r requirements.txt

# Start the application server
python app.py
```

Visit **[http://127.0.0.1:5000](http://127.0.0.1:5000)** in your browser.

---

## Running the Automated Test Suite

```bash
pytest -v
```

All 22 test cases verify API routes, live sync, percentage/CGPA matching, family income limits, state domiciles, and database operations.

---

## REST API Documentation

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/health` | `GET` | Health check returning status and currency (`INR ₹`) |
| `/api/scholarships` | `GET` | Filter by query, domicile, education, stream, or portal |
| `/api/scholarships/<id>` | `GET` | Retrieve single scholarship details |
| `/api/match` | `POST` | Match student profile and return scored results in INR |
| `/api/sync/scholarships` | `POST` | Trigger live sync of newly announced Indian scholarships |
| `/api/sync/status` | `GET` | Get last sync timestamp and active registry count |
| `/api/stats` | `GET` | Overall All-India scholarship funding metrics |
| `/api/partners/inquire` | `POST` | Submit CSR or university partnership inquiries |
| `/api/partners/scholarships` | `POST` | Register/sponsor a scholarship opportunity |
| `/api/export/scholarships` | `GET` | Export open catalog in CSV or JSON format |

---

## License

This project is licensed under the MIT License.
