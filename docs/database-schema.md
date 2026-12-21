# Database schema

CampusFix uses two SQLite tables in `instance/campusfix.db`. The [schema](../schema.sql) creates missing tables and indexes. [database.py](../database.py) enables foreign keys on every application connection.

## users

| Column | SQLite type | Rules and purpose |
| --- | --- | --- |
| id | INTEGER | Primary key |
| full_name | TEXT | Required, 2–80 characters after trimming |
| registration_number | TEXT | Unique with NOCASE comparison, required for students, nullable for administrators |
| email | TEXT | Required, unique with NOCASE comparison |
| password_hash | TEXT | Required Werkzeug password hash |
| role | TEXT | Required, Student or Administrator |
| created_at | DATETIME | Required, defaults to CURRENT_TIMESTAMP |

The registration handler trims the name, normalizes email to lowercase and registration number to uppercase, checks confirmation and assigns the Student role. The administrator command creates accounts with a null registration number.

## complaints

| Column | SQLite type | Rules and purpose |
| --- | --- | --- |
| id | INTEGER | Primary key, displayed with a CMP- prefix and at least four digits |
| user_id | INTEGER | Required foreign key to users.id |
| title | TEXT | Required, 1–120 trimmed characters |
| category | TEXT | Required, one of the six categories below |
| location | TEXT | Required, 1–100 trimmed characters |
| description | TEXT | Required, 1–1,500 trimmed characters |
| status | TEXT | Required, defaults to Pending, also permits In Progress and Resolved |
| created_at | DATETIME | Required, defaults to CURRENT_TIMESTAMP |
| updated_at | DATETIME | Required, defaults to CURRENT_TIMESTAMP and is set on status updates |

Allowed categories are Classroom, Laboratory, Furniture, Electricity, Internet Connectivity and Other. SQLite stores UTC timestamps. The interface displays Pakistan time (UTC+5).

## Relationships and indexes

One user can have zero or more complaints. Every complaint has one owner. The foreign key has no cascading delete. The application restricts creation to students, checks ownership for student reads and permits only administrators to update status. The current status and most recent update time are stored on the complaint.

| Index | Columns | Use |
| --- | --- | --- |
| by_student | user_id, id | Student complaint lists ordered by ID |
| by_status | status | Status filters |
| by_category | category | Category filters |

SQLite also maintains unique indexes for email and registration number. Dashboard and report totals come from grouped complaint queries. Resolution rate is the number resolved divided by the total, expressed as a percentage rounded to one decimal place. An empty set displays 0%.
