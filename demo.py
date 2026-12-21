"""Local, optional fixtures. Never overwrite existing accounts."""
import secrets
from datetime import datetime, timedelta

import click
from werkzeug.security import check_password_hash

ISSUES = [
    (0,'Projector not working','Room A-204','The projector turns on but shows no signal with either HDMI cable.'),
    (4,'Frequent Wi-Fi disconnections','Computer Lab 2','The campus network drops every few minutes during practical sessions.'),
    (2,'Broken chairs in lecture hall','Lecture Hall 1','Three chairs in the front row have cracked seats.'),
    (3,'Power interruptions','Academic Block A','Lights and fans switch off during afternoon lectures.'),
    (0,'Air conditioner blowing warm air','Classroom B-102','Cooling has stopped even at the lowest temperature setting.'),
    (1,'Damaged microscope lens','Biology Lab','The objective lens on microscope 4 is scratched.'),
    (5,'Leaking water cooler','Library entrance','Water collects under the cooler near the main entrance.'),
    (2,'Loose desk legs','Reading room','The two desks by the south window wobble when used.'),
    (3,'Flickering corridor lights','Block B, first floor','Two ceiling lights flicker throughout the day.'),
    (4,'Weak wireless signal','Central Library','The study area at the back has very poor reception.'),
    (1,'Workstation fails to start','Computer Lab 1','PC 12 stops at the startup screen.'),
    (0,'Whiteboard needs replacement','Room C-105','Old marker stains make new writing hard to read.'),
    (2,'Damaged cupboard hinges','Seminar Hall','The storage cupboard door beside the lectern hangs loose.'),
    (5,'Blocked washbasin','Student Centre','The basin nearest the door drains very slowly.'),
    (3,'Ceiling fan stopped working','Lecture Hall 2','The fan above the middle row does not turn.'),
    (1,'Faulty digital balance','Chemistry Lab','The balance on bench 2 displays an error when switched on.'),
    (4,'Network port offline','Lab 3, station 8','The wired connection no longer works at station 8.'),
    (0,'Window latch broken','Room A-101','The window next to the door cannot be secured.'),
    (2,'Loose bench outside library','Library courtyard','The wooden seat is coming away from its frame.'),
    (3,'Lights out near main stairs','Academic Block C','Both lights on the second landing are out.'),
]


def seed(connection, instance, add_user, categories, statuses):
    path = instance / 'demo.txt'
    names = ['Samia Khan','Ayesha Malik','Hamza Ali','Noor Ahmed','Usman Tariq','Sara Zafar']
    emails = [f'{x}@campusfix.test' for x in ['admin','ayesha','hamza','noor','usman','sara']]
    passwords = dict(line.split() for line in path.read_text().splitlines()) if path.exists() else {}
    ids = []
    with connection:
        connection.execute('BEGIN IMMEDIATE')
        for i, (name, email) in enumerate(zip(names, emails)):
            role = 'Student' if i else 'Administrator'
            row = connection.execute('SELECT * FROM users WHERE email=?', (email,)).fetchone()
            if row:
                if row['role'] != role or not check_password_hash(row['password_hash'], passwords.get(email,'')):
                    raise click.ClickException('Demo email conflict. No accounts changed.')
                ids.append(row['id'])
            else:
                password = passwords.setdefault(email, secrets.token_urlsafe(12))
                ids.append(add_user(name, f'FA23-BCS-{i:03}' if i else None, email, password, role))
        for i, (category, title, location, description) in enumerate(ISSUES):
            user = ids[1+i%5]
            created = datetime.utcnow().replace(microsecond=0)-timedelta(days=20-i)
            status = statuses[(2,1,0,2,1,2,0)[i%7]]
            updated = created + timedelta(hours=8 if status != 'Pending' else 0)
            connection.execute('''INSERT INTO complaints(user_id,title,category,location,description,status,created_at,updated_at)
                SELECT ?,?,?,?,?,?,?,? WHERE NOT EXISTS (SELECT 1 FROM complaints WHERE user_id=? AND title=?)''',
                (user,title,categories[category],location,description,status,str(created),str(updated),user,title))
        path.touch(mode=0o600)
        path.write_text(''.join(f'{email} {passwords[email]}\n' for email in emails))
    click.echo(f'Demo login details saved in {path}')
