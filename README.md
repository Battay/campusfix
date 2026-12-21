# CampusFix

**Campus Complaint and Maintenance Management System**<br>
COMSATS University Islamabad, Sahiwal Campus<br>
Software Project Management (CSE-494)

CampusFix is a local web application for reporting and tracking campus maintenance problems. A student submits an issue and receives a reference such as `CMP-0001`. An administrator can review the complaint, update its status and check resolution rates across campus. Students see the latest status when they refresh.

![CampusFix administrator dashboard with status distribution and category counts](docs/screenshots/07-admin-dashboard.png)

## Project objectives

- Collect the location, category and description needed to investigate a maintenance issue.
- Give students a private record of their complaints and the current status of each one.
- Help administrators identify recurring issues and measure the proportion resolved.

## Three functional modules

| Module | Student | Administrator |
| --- | --- | --- |
| Authentication and user management | Register and sign in or out | Sign in or out with a locally provisioned account |
| Complaint management | Submit a complaint, search by title or ID, filter by status and view personal records | Search all complaints, filter by category or status, review student details and update status |
| Reporting and summary | View personal counts, recent complaints and a distribution chart | Review campus totals, category comparisons and resolution rate, then print the summary |

Only the local administrator command can provision a new administrator outside demo setup. The registration form always creates a student.

## Technology

| Layer | Implementation |
| --- | --- |
| Interface | HTML5, Jinja2, CSS, inline SVG and vanilla JavaScript |
| Server | Python 3.11, Flask and Werkzeug password hashing |
| Persistence | SQLite through Python’s sqlite3 module |
| Verification | Python unittest, Flask test client and desktop browser checks |

CampusFix runs offline after dependency installation. It uses local static assets and CSS charts.

## Run locally

From the project directory on macOS, create a virtual environment with `python3 -m venv .venv` only if one does not already exist.

```sh
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask init-db
python -m flask demo
python app.py
```

Open [CampusFix on port 5001](http://127.0.0.1:5001). Stop the foreground server with Control-C and restart with `.venv/bin/python app.py`.

The optional demo command creates one administrator, five students and 20 fictional complaints on a clean database. Run `cat instance/demo.txt` privately to find the generated passwords. Sign in as `admin@campusfix.test` or `ayesha@campusfix.test`. Repeating demo setup preserves existing status updates and passwords.

To start without sample data, omit the demo command and run `python -m flask create-admin` in the activated environment. Follow the prompts, then use student registration for student accounts. See the [installation guide](docs/installation-guide.md) for the full procedure.

## Database schema

The database lives at `instance/campusfix.db`. Each user can own many complaints. Every complaint references one user through an enforced foreign key.

| Table | Columns |
| --- | --- |
| users | id (PK), full_name, registration_number (unique), email (unique), password_hash, role, created_at |
| complaints | id (PK), user_id (FK to users.id), title, category, location, description, status, created_at, updated_at |

See the [schema reference](docs/database-schema.md) for constraints, indexes and timestamp handling. The [SQL definition](schema.sql) is the source of truth.

## Verification

```sh
.venv/bin/python -m unittest discover -s tests -v
```

**16 tests passed, 0 failures, 0 errors** in the Phase 2 run (4.603 seconds). Each test uses a fresh temporary SQLite database. Browser checks covered ten pages at three viewport widths and a one-page report printout.

- [Test cases](docs/test-cases.md) and [recorded results](docs/test-results.md)
- [Desktop screenshots](docs/screenshots/) and [development progress](docs/progress.md)

## Project structure

```text
campusfix/
├── app.py                Flask routes, authorization, summaries and commands
├── database.py           Database lifecycle and initialization
├── demo.py               Optional fictional accounts and complaints
├── schema.sql            Tables, constraints and indexes
├── requirements.txt      Pinned runtime dependencies
├── templates/
│   ├── admin/            Administrator views and reports
│   ├── student/          Student views and shared dashboard structure
│   └── ...               Shared layout, authentication, tables and illustration
├── static/
│   ├── css/              Screen, responsive and print styles
│   └── js/               Form controls, navigation and printing
├── tests/test_app.py     Automated test suite
├── docs/                 Guides, verification evidence and screenshots
└── instance/             Local runtime files, excluded from Git
```

Keep the database, session key and generated login file private. The Flask development server is intended for local use on the loopback interface.
