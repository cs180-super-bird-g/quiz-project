"""Andrew's registration and login helpers adapted to the API's SQLite schema.

The caller owns the transaction and handles HTTP responses and bearer tokens.
"""

import time

import password


def registerUser(username, plainPass, connection):
    password_hash = password.hashPass(plainPass)
    cursor = connection.execute(
        '''INSERT INTO users (name, auth, time_created, authority)
           VALUES (?, ?, ?, 1)''',
        (username, password_hash, int(time.time())),
    )
    return connection.execute(
        'SELECT * FROM users WHERE id = ?', (cursor.lastrowid,)
    ).fetchone()


def loginUser(username, plainPass, connection):
    user = connection.execute(
        'SELECT * FROM users WHERE name = ?', (username,)
    ).fetchone()
    if user is None or not password.verifyPass(plainPass, user['auth']):
        return None
    return user
