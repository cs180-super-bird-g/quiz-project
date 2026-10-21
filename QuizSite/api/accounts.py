"""Account registration, login, profile changes, and removal."""
import sqlite3
import time

from flask import Blueprint, jsonify

from .auth import (
    current_user,
    hash_password,
    new_token,
    require_current_password,
    verify_password,
)
from .common import APIError, read_body, transaction
from .validation import validate_name
from database import get_db

accounts = Blueprint('accounts', __name__, url_prefix='/api')


def public_user(user):
    return {field: user[field] for field in ('id', 'name', 'time_created')}


def execute_account_write(db, sql, parameters):
    """Translate a duplicate username into the API's conflict response."""
    try:
        return db.execute(sql, parameters)
    except sqlite3.IntegrityError as error:
        if 'users.name' in str(error):
            raise APIError('Username already taken', 409) from None
        raise


@accounts.post('/auth/register')
@transaction
def register():
    body = read_body({'name', 'password'}, {'name', 'password'})
    name = validate_name(body['name'])
    password_hash = hash_password(body['password'])
    token, digest = new_token()
    db = get_db()
    cursor = execute_account_write(
        db,
        '''INSERT INTO users (name, auth, token, time_created, authority)
           VALUES (?, ?, ?, ?, 1)''',
        (name, password_hash, digest, int(time.time())),
    )
    user = db.execute(
        'SELECT * FROM users WHERE id = ?', (cursor.lastrowid,)
    ).fetchone()
    return jsonify(token=token, token_type='Bearer', user=public_user(user)), 201


@accounts.post('/auth/login')
@transaction
def login():
    body = read_body({'name', 'password'}, {'name', 'password'})
    if not isinstance(body['name'], str) or not body['name'].strip():
        raise APIError('Name must be a non-empty string')
    if not isinstance(body['password'], str) or not body['password']:
        raise APIError('Password must be a non-empty string')
    db = get_db()
    user = db.execute(
        'SELECT * FROM users WHERE name = ?', (body['name'].strip(),)
    ).fetchone()
    if user is None or not verify_password(user['auth'], body['password']):
        raise APIError('Invalid name or password', 401)
    token, digest = new_token()
    db.execute('UPDATE users SET token = ? WHERE id = ?', (digest, user['id']))
    return jsonify(token=token, token_type='Bearer', user=public_user(user))


@accounts.get('/auth/me')
def me():
    return jsonify(public_user(current_user()))


@accounts.patch('/auth/me')
@transaction
def edit_account():
    user = current_user()
    body = read_body({'current_password', 'name', 'password'}, {'current_password'})
    if not {'name', 'password'} & body.keys():
        raise APIError('Provide a name or password to change')
    require_current_password(user, body)
    name = validate_name(body['name']) if 'name' in body else user['name']
    password_hash = user['auth']
    digest = user['token']
    if 'password' in body:
        password_hash = hash_password(body['password'])
        digest = ''  # A password change requires a new login.
    db = get_db()
    execute_account_write(
        db,
        'UPDATE users SET name = ?, auth = ?, token = ? WHERE id = ?',
        (name, password_hash, digest, user['id']),
    )
    updated = db.execute('SELECT * FROM users WHERE id = ?', (user['id'],)).fetchone()
    return jsonify(public_user(updated))


@accounts.delete('/auth/me')
@transaction
def remove_account():
    user = current_user()
    body = read_body({'current_password'}, {'current_password'})
    require_current_password(user, body)
    db = get_db()
    owned_quiz = db.execute(
        'SELECT 1 FROM quizzes WHERE owner_id = ? LIMIT 1', (user['id'],)
    ).fetchone()
    if owned_quiz is not None:
        raise APIError('Delete your quizzes before removing your account', 409)
    db.execute('DELETE FROM users WHERE id = ?', (user['id'],))
    return '', 204


@accounts.post('/auth/logout')
@transaction
def logout():
    user = current_user()
    get_db().execute('UPDATE users SET token = ? WHERE id = ?', ('', user['id']))
    return '', 204


@accounts.get('/users/<int:user_id>')
def get_user(user_id):
    user = get_db().execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    if user is None:
        raise APIError('User not found', 404)
    return jsonify(public_user(user))
