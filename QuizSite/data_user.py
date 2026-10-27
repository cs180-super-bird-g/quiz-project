import json
from time import time
from data_common import *
import database_functions as db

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
        self.time_created : int = 0
        self.settings : dict = {}
        self.authority : AuthorityEnum = AuthorityEnum.GUEST
    @staticmethod
    def from_id(user_id : int) -> 'User | None':
        """Returns the User entry with the given id, or none if none is found"""
        try:
            data = db.provider.get_user_data(user_id)
            user = User()
            user.user_id = data['UserId']
            user.name = data['Name']
            user.time_created = data['TimeCreated']
            user.settings = data['Settings']
            user.authority = data['Authority']
            return user
        except ValueError:
            return None
    @staticmethod
    def new_user(name : str) -> 'User':
        """Creates a new user with the given name.
        Returns ValueError if the name is invalid."""
        # TODO: Password stuff
        # checks
        if not (User.is_name_valid(name)):
            raise ValueError
        u = User()
        u.name = name
        u.authority = AuthorityEnum.USER
        u.time_created = int(time())
        u.settings = {}
        data = {}
        data['Name'] = u.name
        data['TimeCreated'] = u.time_created
        data['Settings'] = json.dumps(u.settings)
        data['Authority'] = int(u.authority)
        data['PasswordHash'] = '_'
        u.user_id = db.provider.new_user_data(data)
        return u
    @staticmethod
    def is_name_valid(name : str) -> bool:
        """Validates that the given name is valid for a User"""
        # TODO: Do
        return True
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
