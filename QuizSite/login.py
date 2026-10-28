"""Andrew's login helpers using Ruben's shared database provider."""
import time
import password


def registerUser(username, plainPass, provider):
    user_id = provider.new_user_data({
        'Name': username,
        'PasswordHash': password.hashPass(plainPass),
        'TimeCreated': int(time.time()),
        'Settings': '{}',
        'Authority': 1,
    })
    return provider.get_user_data(user_id)


def loginUser(username, plainPass, provider):
    user = provider.get_user_by_name(username)
    if user is None or not password.verifyPass(plainPass, user['PasswordHash']):
        return None
    return user
