# CampusFix test cases

Each case starts with a new temporary SQLite database, two students and one administrator. The Flask test client supplies a valid CSRF token unless the case tests token rejection. The sample issue is a broken chair in Room B. The [test implementation](../tests/test_app.py) and [execution results](test-results.md) use the same identifiers through the mapping below.

| ID | Description | Preconditions | Steps | Expected result | Actual result | Status |
| --- | --- | --- | --- | --- | --- | --- |
| CF-01 | Student registration | New email and registration number | Submit valid details with an administrator role field, then sign in | Create a student only | Account created as Student and welcome shown | Pass |
| CF-02 | Student login | Student account | Submit valid student credentials | Show student navigation | My Complaints appeared | Pass |
| CF-03 | Administrator login | Administrator account | Submit valid administrator credentials | Show management navigation | Manage Complaints appeared | Pass |
| CF-04 | Invalid password | Existing student | Submit wrong password and request dashboard | Reject login and redirect protected request | Error displayed and dashboard returned 302 | Pass |
| CF-05 | Duplicate registration | Existing email and registration number | Try each identifier separately with changed letter case | Reject both attempts | Both rejected and user count stayed at three | Pass |
| CF-06 | Submit complaint | Signed-in student, no complaints | Submit the sample issue | Assign first ID and Pending status | CMP-0001 displayed and Pending stored | Pass |
| CF-07 | Empty complaint | Signed-in student | Post an empty form with a valid token | Show validation message without inserting | Required-field message shown and zero records stored | Pass |
| CF-08 | Update status | Student has submitted the sample issue | Sign in as administrator, inspect details, send invalid status, then resolve and sign back in as owner | Reject invalid status and show persisted resolution to owner | Registration number visible, invalid update returned 400 and owner saw Resolved | Pass |
| CF-09 | Administrative access | Anonymous client, then student | Open reports anonymously, repeat as student and try updating status | Redirect anonymous client and deny student requests | Received 302, 403 and 403 | Pass |
| CF-10 | Complaint ownership | First student submitted a complaint | Sign in as second student, request details, search by ID and open dashboard | Hide the other student's data | Details returned 404, title absent and total zero | Pass |
| CF-11 | Statistics | Two submissions | Resolve one as administrator and inspect dashboard and reports | Two total, one pending, zero in progress, one resolved and 50% resolution | Both pages matched all five values | Pass |
| CF-12 | Logout | Signed-in student | Submit logout and reopen dashboard | Show login and restrict dashboard | Welcome Back appeared and dashboard returned 302 | Pass |
| CF-13 | CSRF rejection | Signed-in student | Submit issue without a token and logout with a wrong token | Reject both POST requests | Both returned 400 | Pass |
| CF-14 | Search and filters | One pending furniture issue | Search lowercase ID, filter Resolved, then search student with Furniture and filter Other as administrator | Include only matching records | ID and student searches matched, mismatched filters excluded the issue | Pass |
| CF-15 | Server validation | Fresh database | Try malformed email, mismatched passwords and blank name, then invalid category, long description and blank title | Do not insert invalid rows | Three users and zero complaints remained | Pass |
| CF-16 | Main routes | Anonymous, student and administrator sessions | Load public pages, student dashboard, submission, list, then administrator reports and submission | Serve permitted pages and block administrator submission | Permitted requests returned 200 and administrator submission returned 403 | Pass |
