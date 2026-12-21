import re
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps
from pathlib import Path

import click
from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from database import close_db, db, init_db

app = Flask(__name__)
instance = Path(app.instance_path)
instance.mkdir(exist_ok=True)
key = instance / 'session.key'
if not key.exists():
    key.touch(mode=0o600, exist_ok=False)
    key.write_bytes(secrets.token_bytes(32))
app.config.update(SECRET_KEY=key.read_bytes(), DATABASE=instance / 'campusfix.db',
                  SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax',
                  PERMANENT_SESSION_LIFETIME=timedelta(hours=8), MAX_CONTENT_LENGTH=65536)
app.teardown_appcontext(close_db)
STUDENT, ADMIN = 'Student', 'Administrator'
CATEGORIES = ('Classroom', 'Laboratory', 'Furniture', 'Electricity', 'Internet Connectivity', 'Other')
STATUSES = ('Pending', 'In Progress', 'Resolved')
PKT = timezone(timedelta(hours=5))
JOIN = '''SELECT c.*, u.full_name, u.registration_number, u.email
          FROM complaints c JOIN users u ON c.user_id=u.id'''
app.jinja_env.globals.update(categories=CATEGORIES, statuses=STATUSES)


@app.template_filter('date')
def display_date(timestamp, fmt='%d %b %Y'):
    return datetime.fromisoformat(timestamp).replace(tzinfo=timezone.utc).astimezone(PKT).strftime(fmt)


@app.before_request
def load_user():
    if request.endpoint == 'static':
        return
    if request.method == 'POST':
        token = request.form.get('csrf', '')
        if not token or not secrets.compare_digest(token.encode(), session.get('csrf', '').encode()):
            abort(400, 'Form expired. Reload the page and try again.')
    session.setdefault('csrf', secrets.token_urlsafe())
    g.user = db().execute('SELECT * FROM users WHERE id=?', (session.get('uid'),)).fetchone()
    g.admin = bool(g.user and g.user['role'] == ADMIN)
    g.folder = 'admin/' if g.admin else 'student/'
    g.today = datetime.now(PKT).strftime('%A, %d %B %Y')


@app.after_request
def headers(response):
    if request.endpoint != 'static':
        response.headers['Cache-Control'] = 'no-store'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    return response


def protected(role=None):
    def wrapper(view):
        @wraps(view)
        def checked(*args, **kwargs):
            if not g.user:
                return redirect(url_for('login'))
            if role and g.user['role'] != role:
                abort(403)
            return view(*args, **kwargs)
        return checked
    return wrapper


def field(name):
    return request.form.get(name, '').strip()


def valid_email(email):
    return len(email) <= 254 and re.fullmatch(r'[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+', email)


@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if g.user:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        user = db().execute('SELECT * FROM users WHERE email=?', (field('email').lower(),)).fetchone()
        if user and check_password_hash(user['password_hash'], request.form.get('password', '')):
            session.clear()
            session.permanent = True
            session['uid'] = user['id']
            return redirect(url_for('dashboard'))
        flash('Incorrect email or password.', 'error')
    return render_template('login.html', title='Sign In')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if g.user:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        name, reg = field('full_name'), field('registration_number').upper()
        email, password = field('email').lower(), request.form.get('password', '')
        if not 2 <= len(name) <= 80 or not any(c.isalpha() for c in name):
            flash('Enter a full name of 2–80 characters.', 'error')
        elif not re.fullmatch('[A-Z0-9][A-Z0-9-]{2,29}', reg):
            flash('Use 3–30 letters, digits or hyphens for your registration number.', 'error')
        elif not valid_email(email):
            flash('Enter a valid email address.', 'error')
        elif not 8 <= len(password) <= 128 or not password.strip():
            flash('Use a password of 8–128 characters.', 'error')
        elif password != request.form.get('confirm_password'):
            flash('Passwords do not match.', 'error')
        else:
            try:
                add_user(name, reg, email, password, STUDENT)
                db().commit()
            except sqlite3.IntegrityError:
                flash('Email or registration number already registered.', 'error')
            else:
                flash('Account created. Please sign in.')
                return redirect(url_for('login'))
    return render_template('register.html', title='Student Registration')


def add_user(name, reg, email, password, role):
    return db().execute('''INSERT INTO users(full_name,registration_number,email,password_hash,role)
                         VALUES(?,?,?,?,?)''', (name, reg, email, generate_password_hash(password), role)).lastrowid


@app.post('/logout')
@protected()
def logout():
    session.clear()
    return redirect(url_for('login'))


def summary():
    where, args = ('', ()) if g.admin else (' WHERE user_id=?', (g.user['id'],))
    rows = db().execute('SELECT category,status,count(*) n FROM complaints' + where +
                        ' GROUP BY category,status', args).fetchall()
    counts = {s: sum(r['n'] for r in rows if r['status'] == s) for s in STATUSES}
    bars = {c: sum(r['n'] for r in rows if r['category'] == c) for c in CATEGORIES}
    total = sum(counts.values())
    return dict(total=total, counts=counts, bars=bars, rate=round(100*counts['Resolved']/(total or 1), 1))


@app.get('/dashboard')
@protected()
def dashboard():
    where, args = ('', ()) if g.admin else (' WHERE c.user_id=?', (g.user['id'],))
    recent = db().execute(JOIN + where + ' ORDER BY c.id DESC LIMIT 5', args).fetchall()
    return render_template(g.folder+'dashboard.html', title='Dashboard', rows=recent, **summary())


@app.get('/reports')
@protected(ADMIN)
def reports():
    return render_template('admin/reports.html', title='Reports', **summary())


@app.route('/submit', methods=['GET', 'POST'])
@protected(STUDENT)
def submit():
    if request.method == 'POST':
        title, category, location, description = map(field, ('title','category','location','description'))
        if category not in CATEGORIES or not all((title, location, description)):
            flash('Fill in every field and select a valid category.', 'error')
        elif len(title)>120 or len(location)>100 or len(description)>1500:
            flash('Limit title to 120, location to 100 and description to 1,500 characters.', 'error')
        else:
            with db():
                cid = db().execute('''INSERT INTO complaints(user_id,title,category,location,description)
                                    VALUES(?,?,?,?,?)''', (g.user['id'], title, category, location, description)).lastrowid
            flash(f'Complaint CMP-{cid:04d} submitted successfully.')
            return redirect(url_for('details', cid=cid))
    return render_template('student/submit_complaint.html', title='Submit Complaint')


@app.get('/complaints')
@protected()
def complaints():
    query = JOIN + ' WHERE 1=1'
    args = []
    if not g.admin:
        query += ' AND c.user_id=?'
        args.append(g.user['id'])
    for column in (['status','category'] if g.admin else ['status']):
        if request.args.get(column):
            query += ' AND c.' + column + '=?'
            args.append(request.args[column])
    search = request.args.get('q','').strip().lower()
    if search:
        fields = ['c.title', "printf('CMP-%04d', c.id)"]
        if g.admin:
            fields += ['u.full_name','u.registration_number','c.location']
        query += ' AND (' + ' OR '.join(f'instr(lower({f}),?)' for f in fields) + ')'
        args.extend([search]*len(fields))
    rows = db().execute(query+' ORDER BY c.id DESC', args).fetchall()
    return render_template(g.folder+'complaints.html', rows=rows,
                           title='Manage Complaints' if g.admin else 'My Complaints')


@app.get('/complaints/<int:cid>')
@protected()
def details(cid):
    row = db().execute(JOIN+' WHERE c.id=?', (cid,)).fetchone()
    if not row or (not g.admin and row['user_id'] != g.user['id']):
        abort(404)
    return render_template(g.folder+'complaint_details.html', title='Complaint Details', row=row)


@app.post('/complaints/<int:cid>/status')
@protected(ADMIN)
def update(cid):
    status = field('status')
    if status not in STATUSES:
        abort(400, 'Invalid status.')
    with db():
        if not db().execute('UPDATE complaints SET status=?,updated_at=CURRENT_TIMESTAMP WHERE id=?',
                            (status, cid)).rowcount:
            abort(404)
    flash('Complaint status updated.')
    return redirect(url_for('details', cid=cid))


@app.cli.command('init-db')
def initialize():
    init_db()
    click.echo('Database ready.')


@app.cli.command('create-admin')
@click.option('--email', prompt=True)
@click.option('--name', prompt=True)
@click.password_option()
def create_admin(email, name, password):
    init_db()
    if not valid_email(email) or not 2 <= len(name.strip()) <= 80 or not 8 <= len(password) <= 128 or not password.strip():
        raise click.ClickException('Check email, name (2–80) and password (8–128).')
    try:
        with db():
            add_user(name.strip(), None, email.lower(), password, ADMIN)
    except sqlite3.IntegrityError:
        raise click.ClickException('Email already registered.')
    click.echo('Administrator created.')


@app.cli.command('demo')
def demo():
    from demo import seed
    init_db()
    seed(db(), instance, add_user, CATEGORIES, STATUSES)


if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(host='127.0.0.1', port=5001)
