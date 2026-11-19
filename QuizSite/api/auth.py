"""Password input validation and bearer-token authentication."""
import hashlib
import secrets

from flask import request

from .common import APIError
from data_user import User


def validate_password(password):
    if not isinstance(password, str) or not 15 <= len(password) <= 128:
        raise APIError('Password must be 15-128 characters')
    if len(password.encode('utf-8')) > 72:
        raise APIError('Password must be at most 72 UTF-8 bytes')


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
    user = User.from_token(bearer_token_hash())
    if user is None:
        raise APIError('Invalid or missing token', 401)
    return user


def require_current_password(user, body):
    if not isinstance(body['current_password'], str) or not body['current_password']:
        raise APIError('Password must be a non-empty string')
    if not user.verify_password(body['current_password']):
        raise APIError('Invalid current password', 401)
