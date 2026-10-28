"""Andrew's bcrypt password helpers, with support for existing API accounts."""

import bcrypt
from werkzeug.security import check_password_hash


def hashPass(plainTextPass: str) -> str:
    password_bytes = plainTextPass.encode('utf-8')
    if len(password_bytes) > 72:
        raise ValueError('Password must be at most 72 UTF-8 bytes')
    hashed_bytes = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    return hashed_bytes.decode('utf-8')


def verifyPass(plainTextPass: str, storeHashStr: str) -> bool:
    if not storeHashStr:
        return False

    # Accounts created before the bcrypt integration retain their scrypt hash.
    if storeHashStr.startswith('scrypt:'):
        return check_password_hash(storeHashStr, plainTextPass)

    password_bytes = plainTextPass.encode('utf-8')
    if len(password_bytes) > 72:
        return False
    try:
        return bcrypt.checkpw(password_bytes, storeHashStr.encode('utf-8'))
    except ValueError:
        return False
