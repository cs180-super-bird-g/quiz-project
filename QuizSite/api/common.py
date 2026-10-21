"""Shared JSON request handling, errors, and write transactions."""
from functools import wraps

from flask import request

from database import get_db


class APIError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def read_body(allowed, required=()):
    """Read a JSON object and reject missing or unexpected fields."""
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise APIError('Expected a JSON object')
    if set(body) - set(allowed):
        raise APIError('Unknown request field')
    if set(required) - set(body):
        raise APIError('Missing required field')
    return body


def transaction(route):
    """Serialize writes, including authentication checks, and roll back failures."""
    @wraps(route)
    def wrapped(*args, **kwargs):
        db = get_db()
        with db:
            db.execute('BEGIN IMMEDIATE')
            return route(*args, **kwargs)
    return wrapped
