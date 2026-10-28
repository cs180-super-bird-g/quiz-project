"""Andrew's login helpers using Ruben's shared database provider."""
import time
import password


def registerUser(username, plainPass, provider, email=''):
    user_id = provider.new_user_data({
        'Name': username,
        'Email': email,
        'PasswordHash': password.hashPass(plainPass),
        'TimeCreated': int(time.time()),
        'Settings': '{}',
        'Authority': 1,
    })
    return provider.get_user_data(user_id)


def loginUser(identifier, plainPass, provider, *, by_email=False):
    user = (provider.get_user_by_email(identifier) if by_email
            else provider.get_user_by_name(identifier))
    if user is None or not password.verifyPass(plainPass, user['PasswordHash']):
        return None
    return user
