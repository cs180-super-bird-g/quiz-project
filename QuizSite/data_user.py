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
        return User()
    @staticmethod
    def new_user(name : str) -> 'User':
        """Creates a new user with the given name."""
        return User()
    @staticmethod
    def is_name_valid(name : str) -> bool:
        """Validates that the given name is valid for a User"""
        return False
