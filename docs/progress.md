# CampusFix progress

- Inspected the starter repository and checked Flask in the existing virtual environment.
- Implemented SQLite initialization, registration, sessions, access checks, complaint routes and report queries.
- Added local administrator and demo setup commands.
- Initialized instance/campusfix.db and ran demo setup twice. Confirmed one administrator, five students and 20 complaints across six categories.
- Built shared login and registration views, the inline SVG campus illustration, student and administrator pages, charts and print styling.
- Fixed a Jinja numeric literal in the illustration after the first Safari request failed. Verified the sign-in page and both dashboards in desktop Safari. The administrator saw 20 complaints and 45% resolved. Ayesha saw four complaints.
- Ran the Flask test client suite with separate temporary SQLite databases. All 16 tests passed.
- Checked SQLite integrity, foreign keys and the two-table schema. Verified that Git ignores the database, demo passwords and session key.
- Documented installation, account setup, local startup and tests in README.md.

## Phase 2 — verification and submission preparation

- Re-ran the 16 automated cases. The suite passed in 4.603 seconds. Recorded the command output and mapped each method to its case.
- Checked signed-in views and navigation using a temporary copy of the demonstration database.
- Rendered ten pages at three viewport sizes in headless Chrome. Checked password toggles, the description counter, mobile menu, Escape and the print action.
- Captured and reviewed ten desktop PNGs. Inspected the one-page Chrome print rendering of the administrator summary.
- Prepared a separate local copy of the SQLite database and SQL schema. Checked integrity and foreign keys.
- Expanded the README and added test, schema and installation documentation. Extended Git exclusions for local data, credentials and key files.
- Verified GitHub CLI access and checked for a repository name conflict before preparing the initial commit.
