# CampusFix installation guide

## 1. Prepare Python

Use a terminal in the project root. The verified environment used macOS, Python 3.11.9, Flask 3.1.3 and Werkzeug 3.1.9. A fresh clone needs its own virtual environment. Skip the creation command if the existing environment works.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Installing packages may require internet access. The application itself runs offline.

## 2. Initialize SQLite

```sh
python -m flask init-db
```

This creates missing tables and indexes. The application creates a local signing key under `instance/`. Keep that directory private. A new clone does not include the populated database or credentials.

## 3. Choose an account setup

### Fictional demonstration

```sh
python -m flask demo
cat instance/demo.txt
```

Each line pairs a local demo email with its randomly generated password. Use the administrator account for management and reports or any of the five students for submission and tracking. Keep the output out of screenshots and source control.

The command can be repeated with the same database and login file. If an existing account conflicts, check that the original login file belongs to that database. Do not delete an existing database to resolve a conflict. A standalone database copy contains hashes, so its original demo passwords cannot be retrieved from the database alone.

### New administrator and students

```sh
python -m flask create-admin
```

Enter the administrator email, name and password at the prompts. For student registration use a full name, a unique registration number, a unique email and matching passwords. Registration numbers accept 3–30 letters, digits or hyphens and start with a letter or digit. Passwords must be 8–128 characters.

## 4. Run and verify

```sh
python app.py
```

Open [the local sign-in page](http://127.0.0.1:5001). If the port is occupied, check whether CampusFix is already running before starting a second process. Stop a foreground instance with Control-C.

On a disposable demonstration database, submit a complaint as a student and note its ID. Log out and sign in as the administrator. Search for that ID, update the status and open Reports. Sign back in as the original student to confirm the change.

## 5. Run isolated tests

```sh
.venv/bin/python -m unittest discover -s tests -v
```

The tests create temporary databases and do not require a running server. See [test results](test-results.md). For subsequent launches from the project root, use `.venv/bin/python app.py`.
