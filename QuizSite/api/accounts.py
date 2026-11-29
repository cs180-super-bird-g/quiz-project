"""Account registration, login, profile changes, and removal."""
from flask import Blueprint, jsonify, make_response

from .auth import (
    current_user,
    new_token,
    require_current_password,
    validate_password,
)
from .common import APIError, read_body, transaction
from .validation import validate_email, validate_name
from data_user import User
from database_provider import DuplicateUserError

accounts = Blueprint('accounts', __name__, url_prefix='/api')


def account_user(user):
    """Private profile returned only to the authenticated account owner."""
    return user.to_account_dict()


def account_conflict(error):
    message = (
        'Username already taken'
        if error.field == 'name'
        else 'Email already taken'
    )
    raise APIError(message, 409) from None


@accounts.post('/auth/register')
@transaction
def register():
    body = read_body({'name', 'email', 'password'}, {'name', 'password'})
    name = validate_name(body['name'])
    email = validate_email(body['email']) if 'email' in body else ''
    validate_password(body['password'])
    try:
        user = User.new_user(name, body['password'], email=email)
    except DuplicateUserError as error:
        account_conflict(error)

    token, digest = new_token()
    user.set_token_digest(digest)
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
    user = User.from_email(identifier) if by_email else User.from_name(identifier)
    if user is None or not user.verify_password(body['password']):
        raise APIError('Invalid email or password' if by_email else 'Invalid name or password', 401)
    token, digest = new_token()
    user.set_token_digest(digest)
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
    name = validate_name(body['name']) if 'name' in body else user.name
    email = validate_email(body['email']) if 'email' in body else user.email
    if 'password' in body:
        validate_password(body['password'])
    try:
        user.update_account(name, email, password=body.get('password'))
    except DuplicateUserError as error:
        account_conflict(error)
    return jsonify(account_user(user))


@accounts.delete('/auth/me')
@transaction
def remove_account():
    user = current_user()
    body = read_body({'current_password'}, {'current_password'})
    require_current_password(user, body)
    if user.has_quizzes():
        raise APIError('Delete your quizzes before removing your account', 409)
    user.delete()
    return '', 204


@accounts.post('/auth/logout')
@transaction
def logout():
    user = current_user()
    user.set_token_digest('')
    response = make_response('', 204)
    response.delete_cookie('auth', path='/')
    return response


@accounts.get('/users/<int:user_id>')
def get_user(user_id):
    user = User.from_id(user_id)
    if user is None:
        raise APIError('User not found', 404) from None
    return jsonify(user.to_public_dict())
