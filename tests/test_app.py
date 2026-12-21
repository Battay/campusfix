import secrets
import tempfile
import unittest
from pathlib import Path

from app import ADMIN, STUDENT, add_user, app
from database import db, init_db


class CampusTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        previous = app.config.copy()
        self.addCleanup(app.config.update, previous)
        app.config.update(TESTING=True, DATABASE=Path(temp.name)/'test.db')
        self.client = app.test_client()
        self.password = secrets.token_urlsafe()
        self.registration = dict(email='new@example.test', full_name='New Student',
                                 registration_number='FA24-001', password=self.password,
                                 confirm_password=self.password)
        self.issue = dict(title='Broken chair', category='Furniture',
                          location='Room B', description='Seat is cracked')
        with app.app_context():
            init_db()
            add_user('First Student', 'FA23-001', 'first@example.test', self.password, STUDENT)
            add_user('Other Student', 'FA23-002', 'other@example.test', self.password, STUDENT)
            add_user('Admin User', None, 'admin@example.test', self.password, ADMIN)
            db().commit()

    def post(self, url, **data):
        with self.client.session_transaction() as s:
            token = s.get('csrf')
        if not token:
            self.client.get('/login')
            with self.client.session_transaction() as s:
                token = s['csrf']
        return self.client.post(url, data=dict(data, csrf=token), follow_redirects=True)

    def login(self, who='first'):
        return self.post('/login', email=who+'@example.test', password=self.password)

    def scalar(self, sql):
        with app.app_context():
            return db().execute(sql).fetchone()[0]

    def test_registration(self):
        result = self.post('/register', **self.registration, role=ADMIN)
        self.assertIn(b'Account created', result.data)
        self.assertEqual(self.scalar('SELECT role FROM users WHERE id=4'), STUDENT)
        self.assertIn(b'Welcome back, New', self.login('new').data)

    def test_student_login(self):
        self.assertIn(b'My Complaints', self.login().data)

    def test_admin_login(self):
        self.assertIn(b'Manage Complaints', self.login('admin').data)

    def test_invalid_password(self):
        result = self.post('/login', email='first@example.test', password='invalid')
        self.assertIn(b'Incorrect', result.data)
        self.assertEqual(self.client.get('/dashboard').status_code, 302)

    def test_duplicates(self):
        for change in [dict(email='FIRST@example.test'), dict(registration_number='fa23-001')]:
            result = self.post('/register', **dict(self.registration, **change))
            self.assertIn(b'already registered', result.data)
        self.assertEqual(self.scalar('SELECT count(*) FROM users'), 3)

    def test_submit(self):
        self.login()
        response = self.post('/submit', **self.issue)
        self.assertIn(b'CMP-0001', response.data)
        self.assertEqual(self.scalar('SELECT status FROM complaints'), 'Pending')

    def test_empty(self):
        self.login()
        self.assertIn(b'Fill in every field', self.post('/submit').data)
        self.assertEqual(self.scalar('SELECT count(*) FROM complaints'), 0)

    def test_status(self):
        self.login()
        self.post('/submit', **self.issue)
        self.post('/logout')
        self.login('admin')
        self.assertIn(b'FA23-001', self.client.get('/complaints/1').data)
        self.assertEqual(self.post('/complaints/1/status', status='Unknown').status_code, 400)
        self.post('/complaints/1/status', status='Resolved')
        self.assertEqual(self.scalar('SELECT status FROM complaints'), 'Resolved')
        self.post('/logout')
        self.login()
        self.assertIn(b'Resolved</span>', self.client.get('/complaints/1').data)

    def test_admin_restrictions(self):
        self.assertEqual(self.client.get('/reports').status_code, 302)
        self.login()
        self.assertEqual(self.client.get('/reports').status_code, 403)
        self.assertEqual(self.post('/complaints/1/status', status='Resolved').status_code, 403)

    def test_ownership(self):
        self.login()
        self.post('/submit', **self.issue)
        self.post('/logout')
        self.login('other')
        self.assertEqual(self.client.get('/complaints/1').status_code, 404)
        self.assertNotIn(b'Broken chair', self.client.get('/complaints?q=CMP-0001').data)
        self.assertIn(b'Total Complaints<b>0', self.client.get('/dashboard').data)

    def test_statistics(self):
        self.login()
        self.post('/submit', **self.issue)
        self.post('/submit', **self.issue)
        self.post('/logout')
        self.login('admin')
        self.post('/complaints/2/status', status='Resolved')
        for path in ['/dashboard','/reports']:
            page = self.client.get(path).data
            for value in [b'Total Complaints<b>2',b'Pending<b>1',b'Resolved<b>1',b'In Progress<b>0',b'50%']:
                self.assertIn(value, page)

    def test_logout(self):
        self.login()
        self.assertIn(b'Welcome Back', self.post('/logout').data)
        self.assertEqual(self.client.get('/dashboard').status_code, 302)

    def test_csrf(self):
        self.login()
        self.assertEqual(self.client.post('/submit', data=self.issue).status_code, 400)
        self.assertEqual(self.client.post('/logout', data={'csrf':'wrong'}).status_code, 400)

    def test_filters(self):
        self.login()
        self.post('/submit', **self.issue)
        self.assertIn(b'Broken chair', self.client.get('/complaints?q=cmp-0001').data)
        self.assertNotIn(b'Broken chair', self.client.get('/complaints?status=Resolved').data)
        self.post('/logout')
        self.login('admin')
        self.assertIn(b'Broken chair', self.client.get('/complaints?q=first&category=Furniture').data)
        self.assertNotIn(b'Broken chair', self.client.get('/complaints?category=Other').data)

    def test_validation(self):
        for change in [dict(email='invalid'),dict(confirm_password='different'),dict(full_name=' ')]:
            self.post('/register', **dict(self.registration, **change))
        self.assertEqual(self.scalar('SELECT count(*) FROM users'), 3)
        self.login()
        for change in [dict(category='Invalid'),dict(description='x'*1501),dict(title=' ')]:
            self.post('/submit', **dict(self.issue, **change))
        self.assertEqual(self.scalar('SELECT count(*) FROM complaints'), 0)

    def test_main_routes(self):
        for path in ['/', '/login', '/register']:
            self.assertEqual(self.client.get(path).status_code, 200)
        self.login()
        for path in ['/dashboard','/submit','/complaints']:
            self.assertEqual(self.client.get(path).status_code, 200)
        self.post('/logout')
        self.login('admin')
        self.assertEqual(self.client.get('/submit').status_code, 403)
        self.assertEqual(self.client.get('/reports').status_code, 200)
