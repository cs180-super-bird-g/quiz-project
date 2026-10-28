"""Password hashing and bearer-token authentication."""
import hashlib
import secrets

from flask import request
import password as password_service

from .common import APIError
from database import get_db


def validate_password(password):
    if not isinstance(password, str) or not 15 <= len(password) <= 128:
        raise APIError('Password must be 15-128 characters')
    if len(password.encode('utf-8')) > 72:
        raise APIError('Password must be at most 72 UTF-8 bytes')


def hash_password(password):
    validate_password(password)
    return password_service.hashPass(password)


def verify_password(stored_hash, password):
    if not isinstance(password, str) or not password:
        raise APIError('Password must be a non-empty string')
    return password_service.verifyPass(password, stored_hash)


def token_hash(token):
    return hashlib.sha256(token.encode('utf-8')).hexdigest()


def new_token():
    """Return (raw token for the client, hash for the existing token field)."""
    token = secrets.token_urlsafe(32)
    return token, token_hash(token)


def bearer_token_hash():
    parts = request.headers.get('Authorization', '').split()
    if len(parts) != 2 or parts[0].lower() != 'bearer':
        raise APIError('Invalid or missing token', 401)
    return token_hash(parts[1])


def current_user(required=True):
    if not required and not request.headers.get('Authorization'):
        return None
    user = get_db().execute(
        'SELECT * FROM users WHERE token = ? AND token != ?',
        (bearer_token_hash(), ''),
    ).fetchone()
    if user is None:
        raise APIError('Invalid or missing token', 401)
    return user


def require_current_password(user, body):
    if not verify_password(user['auth'], body['current_password']):
        raise APIError('Invalid current password', 401)
