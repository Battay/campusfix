import sqlite3
from flask import current_app, g


def db():
    if 'connection' not in g:
        g.connection = sqlite3.connect(current_app.config['DATABASE'])
        g.connection.row_factory = sqlite3.Row
        g.connection.execute('PRAGMA foreign_keys=ON')
    return g.connection


def init_db():
    with current_app.open_resource('schema.sql', mode='r') as schema:
        db().executescript(schema.read())


def close_db(error=None):
    connection = g.pop('connection', None)
    if connection is not None:
        connection.close()
