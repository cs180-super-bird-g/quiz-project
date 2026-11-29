"""Compatibility helpers delegating account operations to the User model."""
from data_user import User


def registerUser(username, plainPass, provider, email=''):
    return User.new_user(username, plainPass, email=email, provider=provider)


def loginUser(identifier, plainPass, provider, *, by_email=False):
    user = (User.from_email(identifier, provider) if by_email
            else User.from_name(identifier, provider))
    if user is None or not user.verify_password(plainPass):
        return None
    return user
