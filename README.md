# ScholarFinder

ScholarFinder is an open-source web application and matching engine designed to connect students with scholarships tailored to their academic background, degree level, residency, and impending deadlines.

---

## Key Principles & Business Architecture

1. **Free for All Students**: Scholarship discovery, eligibility checks, and matching are 100% free with zero paywalls and zero ads.
2. **Institutional Partnership Revenue**: The platform is sustained through partnerships with universities, corporate sponsors, and non-profit grant-makers who fund candidate outreach and pipeline authentication.
3. **FERPA & Privacy Conscious**: Student data is never sold to third-party data brokers or marketing firms.

---

## Features

- **Multi-Factor Matching Engine**: Evaluates degree level, field of study, minimum GPA cutoff, geographic residency, citizenship status, financial need, and upcoming deadlines.
- **60-Second Match Wizard**: Quick questionnaire providing match scores (0-100%) and clear eligibility explanations.
- **Application Tracker**: Client-side Kanban board (Saved, In Progress, Submitted, Awarded) with CSV and calendar (.ics) export.
- **Institutional Partner Portal**: Dedicated interface for educational institutions and foundation sponsors to manage listings and review talent pool metrics.
- **RESTful API**: Endpoints for programmatic search, filtering, student evaluation, and institutional submissions.

---

## Project Structure

```text
ScholarFinder/
├── app.py                     # Flask web server and REST API routes
├── config.py                  # Environment and application configuration
├── data/
│   ├── scholarships.json      # Curated dataset of scholarship opportunities
│   └── scholarfinder.db       # SQLite local database
├── scholarfinder/
│   ├── __init__.py
│   ├── database.py            # SQLite schema initialization and helpers
│   ├── matcher.py             # Weighted multi-factor matching engine
│   └── models.py              # Data structures for scholarships and profiles
├── static/
│   ├── css/styles.css         # Custom styling and design rules
│   ├── images/logo.svg        # Application branding
│   └── js/
│       ├── app.js             # Directory search, faceted filters, and quick view
│       ├── matcher.js         # Match wizard client interactions
│       └── tracker.js         # Local application tracker with calendar export
├── templates/
│   ├── base.html              # Core HTML layout with responsive header & footer
│   ├── index.html             # Scholarship directory homepage
│   ├── match.html             # Interactive 60-second matching wizard
│   ├── scholarship_detail.html# Individual opportunity view and checklist
│   ├── tracker.html           # Student kanban dashboard
│   ├── partners.html          # Institutional revenue model & inquiry form
│   ├── partner_portal.html    # Partner dashboard & listing submission
│   ├── about.html             # Mission statement and architecture details
│   ├── 404.html               # Not found error template
│   └── 500.html               # Server error template
├── tests/
│   ├── conftest.py            # Pytest configuration
│   ├── test_api.py            # Integration tests for REST endpoints
│   ├── test_matcher.py        # Algorithm and scoring unit tests
│   └── test_models.py         # Persistence and model tests
├── .github/workflows/ci.yml   # GitHub Actions automated test workflow
├── Dockerfile                 # Container image specification
├── docker-compose.yml         # Container composition
└── requirements.txt           # Python package requirements
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- Git

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/Saurabh1616/ScholarFinder.git
   cd ScholarFinder
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Launch the server:
   ```bash
   python app.py
   ```

4. Open your browser and navigate to:
   ```text
   http://127.0.0.1:5000
   ```

---

## Running Automated Tests

To execute the test suite:

```bash
pytest -v
```

All 23 test cases cover API routes, scoring logic, filtering, and database operations.

---

## REST API Overview

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/health` | `GET` | Service status healthcheck |
| `/api/scholarships` | `GET` | Search and filter scholarships |
| `/api/scholarships/<id>` | `GET` | Retrieve single scholarship details |
| `/api/match` | `POST` | Match student profile and return scored results |
| `/api/stats` | `GET` | Platform statistics and metrics |
| `/api/partners/inquire` | `POST` | Submit an institutional partnership inquiry |
| `/api/partners/scholarships` | `POST` | Partner listing submission |
| `/api/export/scholarships` | `GET` | Export open catalog in CSV or JSON |

---

## License

This project is licensed under the MIT License.
