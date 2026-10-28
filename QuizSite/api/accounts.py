"""Account registration, login, profile changes, and removal."""
import sqlite3
import login as login_service

from flask import Blueprint, jsonify

from .auth import (
    current_user,
    hash_password,
    new_token,
    require_current_password,
    validate_password,
)
from .common import APIError, read_body, transaction
from .validation import validate_email, validate_name
from database_functions import get_provider

accounts = Blueprint('accounts', __name__, url_prefix='/api')


def public_user(user):
    return {'id': user['UserId'], 'name': user['Name'], 'time_created': user['TimeCreated']}


def account_user(user):
    """Private profile returned only to the authenticated account owner."""
    return {**public_user(user), 'email': user['Email']}


def account_conflict(error):
    if 'users.name' in str(error).lower():
        raise APIError('Username already taken', 409) from None
    if 'users.email' in str(error).lower():
        raise APIError('Email already taken', 409) from None
    raise error


@accounts.post('/auth/register')
@transaction
def register():
    body = read_body({'name', 'email', 'password'}, {'name', 'password'})
    name = validate_name(body['name'])
    email = validate_email(body['email']) if 'email' in body else ''
    validate_password(body['password'])
    provider = get_provider()
    try:
        user = login_service.registerUser(name, body['password'], provider, email=email)
    except sqlite3.IntegrityError as error:
        account_conflict(error)

    token, digest = new_token()
    provider.set_user_token(user['UserId'], digest)
    return jsonify(token=token, token_type='Bearer', user=account_user(user)), 201


@accounts.post('/auth/login')
@transaction
def login():
    body = read_body({'name', 'email', 'password'}, {'password'})
    if ('name' in body) == ('email' in body):
        raise APIError('Provide either email or name')
    by_email = 'email' in body
    if by_email:
        identifier = validate_email(body['email'])
    else:
        if not isinstance(body['name'], str) or not body['name'].strip():
            raise APIError('Name must be a non-empty string')
        identifier = body['name'].strip()
    if not isinstance(body['password'], str) or not body['password']:
        raise APIError('Password must be a non-empty string')
    provider = get_provider()
    user = login_service.loginUser(identifier, body['password'], provider, by_email=by_email)
    if user is None:
        raise APIError('Invalid email or password' if by_email else 'Invalid name or password', 401)
    token, digest = new_token()
    provider.set_user_token(user['UserId'], digest)
    return jsonify(token=token, token_type='Bearer', user=account_user(user))


@accounts.get('/auth/me')
def me():
    return jsonify(account_user(current_user()))


@accounts.patch('/auth/me')
@transaction
def edit_account():
    user = current_user()
    body = read_body({'current_password', 'name', 'email', 'password'}, {'current_password'})
    if not {'name', 'email', 'password'} & body.keys():
        raise APIError('Provide a name, email, or password to change')
    require_current_password(user, body)
    name = validate_name(body['name']) if 'name' in body else user['Name']
    email = validate_email(body['email']) if 'email' in body else user['Email']
    password_hash = user['PasswordHash']
    digest = user['Token']
    if 'password' in body:
        password_hash = hash_password(body['password'])
        digest = ''  # A password change requires a new login.
    provider = get_provider()
    try:
        provider.update_account(user['UserId'], name, password_hash, digest, email)
    except sqlite3.IntegrityError as error:
        account_conflict(error)
    updated = provider.get_user_data(user['UserId'])
    return jsonify(account_user(updated))


@accounts.delete('/auth/me')
@transaction
def remove_account():
    user = current_user()
    body = read_body({'current_password'}, {'current_password'})
    require_current_password(user, body)
    provider = get_provider()
    if provider.user_has_quizzes(user['UserId']):
        raise APIError('Delete your quizzes before removing your account', 409)
    provider.delete_user(user['UserId'])
    return '', 204


@accounts.post('/auth/logout')
@transaction
def logout():
    user = current_user()
    get_provider().set_user_token(user['UserId'], '')
    return '', 204


@accounts.get('/users/<int:user_id>')
def get_user(user_id):
    try:
        user = get_provider().get_user_data(user_id)
    except ValueError:
        raise APIError('User not found', 404) from None
    return jsonify(public_user(user))
