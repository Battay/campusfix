# Phase 2 verification results

The Python 3.11.9 Flask test client ran against a fresh temporary SQLite database for each test. All 16 cases passed in 4.603 seconds with no failures or errors. See the [steps and observed results](test-cases.md).

## Recorded unittest output

```text
test_admin_login (test_app.CampusTests.test_admin_login) ... ok
test_admin_restrictions (test_app.CampusTests.test_admin_restrictions) ... ok
test_csrf (test_app.CampusTests.test_csrf) ... ok
test_duplicates (test_app.CampusTests.test_duplicates) ... ok
test_empty (test_app.CampusTests.test_empty) ... ok
test_filters (test_app.CampusTests.test_filters) ... ok
test_invalid_password (test_app.CampusTests.test_invalid_password) ... ok
test_logout (test_app.CampusTests.test_logout) ... ok
test_main_routes (test_app.CampusTests.test_main_routes) ... ok
test_ownership (test_app.CampusTests.test_ownership) ... ok
test_registration (test_app.CampusTests.test_registration) ... ok
test_statistics (test_app.CampusTests.test_statistics) ... ok
test_status (test_app.CampusTests.test_status) ... ok
test_student_login (test_app.CampusTests.test_student_login) ... ok
test_submit (test_app.CampusTests.test_submit) ... ok
test_validation (test_app.CampusTests.test_validation) ... ok

----------------------------------------------------------------------
Ran 16 tests in 4.603s

OK
```

## Traceability

| ID | Test method | ID | Test method |
| --- | --- | --- | --- |
| CF-01 | test_registration | CF-09 | test_admin_restrictions |
| CF-02 | test_student_login | CF-10 | test_ownership |
| CF-03 | test_admin_login | CF-11 | test_statistics |
| CF-04 | test_invalid_password | CF-12 | test_logout |
| CF-05 | test_duplicates | CF-13 | test_csrf |
| CF-06 | test_submit | CF-14 | test_filters |
| CF-07 | test_empty | CF-15 | test_validation |
| CF-08 | test_status | CF-16 | test_main_routes |

## Browser and navigation checks

The Flask test client rendered ten pages using a copy of the demonstration database. The client signed in separately for student and administrator views and requested the linked destinations. The pages and linked routes returned HTTP 200 with the appropriate role. Chrome rendered the resulting HTML with the project stylesheets and JavaScript. Hidden CSRF fields were removed from temporary snapshots. POST workflows were tested with Flask using real form tokens.

| Check | Observed result |
| --- | --- |
| Responsive layout | Ten pages at 390 × 844, 820 × 1180 and 1440 × 1000 CSS pixels. No page-level horizontal overflow in 30 renders. Wide tables use internal scrolling. |
| Browser controls | Password visibility toggled both ways, the mobile menu opened and closed with Escape, and entering three characters displayed 3 / 1500. |
| Print action | Clicking Print Report called the instrumented print function. Chrome print-to-PDF produced one page with counts, charts and six category rows. Navigation and print controls were hidden. |
| Demo data | Administrator summary showed 20 total, 5 pending, 6 in progress and 9 resolved (45%). The selected student had four complaints. |
| SQLite copy | Integrity check returned ok and foreign key check returned no violations. |

These checks used browser viewport sizes and Chrome's print renderer. Physical mobile devices and paper printing were outside this run.

## Desktop evidence

| View | Screenshot |
| --- | --- |
| Sign in | [01-login.png](screenshots/01-login.png) |
| Student registration | [02-registration.png](screenshots/02-registration.png) |
| Student overview | [03-student-dashboard.png](screenshots/03-student-dashboard.png) |
| New complaint | [04-submit-complaint.png](screenshots/04-submit-complaint.png) |
| Personal complaint list | [05-my-complaints.png](screenshots/05-my-complaints.png) |
| Student details | [06-complaint-details.png](screenshots/06-complaint-details.png) |
| Administrator overview | [07-admin-dashboard.png](screenshots/07-admin-dashboard.png) |
| Campus complaint list | [08-manage-complaints.png](screenshots/08-manage-complaints.png) |
| Administrator status form | [09-update-status.png](screenshots/09-update-status.png) |
| Printable summary in screen view | [10-reports.png](screenshots/10-reports.png) |
