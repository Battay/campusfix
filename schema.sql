PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY,
 full_name TEXT NOT NULL CHECK(length(trim(full_name)) BETWEEN 2 AND 80),
 registration_number TEXT COLLATE NOCASE UNIQUE,
 email TEXT COLLATE NOCASE UNIQUE NOT NULL,
 password_hash TEXT NOT NULL,
 role TEXT NOT NULL CHECK(role IN ('Student','Administrator')),
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CHECK(role='Administrator' OR registration_number IS NOT NULL)
);
CREATE TABLE IF NOT EXISTS complaints (
 id INTEGER PRIMARY KEY,
 user_id INTEGER NOT NULL REFERENCES users(id),
 title TEXT NOT NULL CHECK(length(trim(title)) BETWEEN 1 AND 120),
 category TEXT NOT NULL CHECK(category IN ('Classroom','Laboratory','Furniture','Electricity','Internet Connectivity','Other')),
 location TEXT NOT NULL CHECK(length(trim(location)) BETWEEN 1 AND 100),
 description TEXT NOT NULL CHECK(length(trim(description)) BETWEEN 1 AND 1500),
 status TEXT NOT NULL DEFAULT 'Pending' CHECK(status IN ('Pending','In Progress','Resolved')),
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS by_student ON complaints(user_id,id);
CREATE INDEX IF NOT EXISTS by_status ON complaints(status);
CREATE INDEX IF NOT EXISTS by_category ON complaints(category);
