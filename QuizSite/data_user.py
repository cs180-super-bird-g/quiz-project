import json
import re
from time import time
import password as password_service
from data_common import *
import database_functions as db

SESSION_LIFETIME_SECONDS = 24 * 60 * 60


class User():
    user_id      : int
    """user_id: Unique ID of the user
       0 will be used a stand-in for 'invalid user'/'no user' and should not be used."""
    name         : str
    """name: Username of the user"""
    token        : str
    """token: TBD. Potentially API token"""
    time_created : int
    """time_created: The timestamp of when the user was created.
       The value is a number as returned by time.time()"""
    settings     : dict
    """settings: The user's settings dictionary."""
    authority    : AuthorityEnum
    """authority: The permission level of the user.
       AuthorityEnum.GUEST : Should not be associated with an actual account.
       AuthorityEnum.USER  : Normal account.
       AuthorityEnum.ADMIN : Account able to access admin controls."""
    def __init__(self):
        self.user_id : int = 0
        self.name : str = "_invalid_"
        self.token : str = ''
        self.email : str = ''
        self.time_created : int = 0
        self.settings : dict = {}
        self.authority : AuthorityEnum = AuthorityEnum.GUEST
        self._password_hash = ''
        self._token_digest = ''

    @staticmethod
    def from_data(data : dict) -> 'User':
        """Create a model from a provider record, keeping credentials private."""
        user = User()
        user.user_id = data['UserId']
        user.name = data['Name']
        user.email = data['Email']
        user.time_created = data['TimeCreated']
        user.settings = data['Settings']
        user.authority = data['Authority']
        user._password_hash = data['PasswordHash']
        user._token_digest = data['Token']
        return user

    @staticmethod
    def from_id(user_id : int, provider=None) -> 'User | None':
        """Returns the User entry with the given id, or none if none is found"""
        try:
            provider = provider or db.provider
            return User.from_data(provider.get_user_data(user_id))
        except ValueError:
            return None

    @staticmethod
    def from_name(name : str, provider=None) -> 'User | None':
        provider = provider or db.provider
        data = provider.get_user_by_name(name)
        return User.from_data(data) if data is not None else None

    @staticmethod
    def from_email(email : str, provider=None) -> 'User | None':
        provider = provider or db.provider
        data = provider.get_user_by_email(email)
        return User.from_data(data) if data is not None else None

    @staticmethod
    def from_token(token_digest : str, provider=None) -> 'User | None':
        provider = provider or db.provider
        data = provider.get_user_by_token(token_digest, int(time()))
        return User.from_data(data) if data is not None else None

    @staticmethod
    def new_user(name : str, password : str, email : str = '', provider=None) -> 'User':
        """Create a login-capable account through the shared password/provider path."""
        if not User.is_name_valid(name):
            raise ValueError('Invalid username')
        if (not isinstance(password, str) or not 15 <= len(password) <= 128
                or len(password.encode('utf-8')) > 72):
            raise ValueError('Password must be 15-128 characters')
        provider = provider or db.provider
        user_id = provider.new_user_data({
            'Name': name.strip(),
            'Email': email,
            'PasswordHash': password_service.hashPass(password),
            'TimeCreated': int(time()),
            'Settings': '{}',
            'Authority': int(AuthorityEnum.USER),
        })
        user = User.from_id(user_id, provider)
        if user is None:
            raise RuntimeError('Created user could not be loaded')
        return user

    @staticmethod
    def is_name_valid(name : str) -> bool:
        return isinstance(name, str) and re.fullmatch(r'[A-Za-z0-9_]{3,30}', name.strip()) is not None

    def verify_password(self, password : str) -> bool:
        return isinstance(password, str) and bool(password) and password_service.verifyPass(
            password, self._password_hash
        )

    def set_token_digest(self, token_digest : str):
        expires_at = int(time()) + SESSION_LIFETIME_SECONDS if token_digest else 0
        db.provider.set_user_token(self.user_id, token_digest, expires_at)
        self._token_digest = token_digest

    def update_account(self, name : str, email : str, password=None):
        """Save editable account fields without exposing database column names."""
        password_hash = self._password_hash
        token_digest = self._token_digest
        if password is not None:
            if (not isinstance(password, str) or not 15 <= len(password) <= 128
                    or len(password.encode('utf-8')) > 72):
                raise ValueError('Password must be 15-128 characters')
            password_hash = password_service.hashPass(password)
            token_digest = ''

        db.provider.update_account(
            self.user_id, name, password_hash, token_digest, email
        )
        self.name = name
        self.email = email
        self._password_hash = password_hash
        self._token_digest = token_digest

    def has_quizzes(self) -> bool:
        return db.provider.user_has_quizzes(self.user_id)

    def delete(self):
        db.provider.delete_user(self.user_id)

    def to_public_dict(self) -> dict:
        return {
            'id': self.user_id,
            'name': self.name,
            'time_created': self.time_created,
        }

    def to_account_dict(self) -> dict:
        return {**self.to_public_dict(), 'email': self.email}

    def update_record(self):
        """Updates the database record of the User entry with the calling object's data.
           Does not update password or auth data."""
        # update record
        d = {}
        d['Name'] = self.name
        d['TimeCreated'] = self.time_created
        d['Settings'] = json.dumps(self.settings)
        d['Authority'] = int(self.authority)
        d['TimeCreated'] = self.time_created

        db.provider.update_user_data(self.user_id, d)
