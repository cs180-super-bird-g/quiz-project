from data_common import *

class User():
    user_id      : int
    name         : str
    token        : str
    ## result of time.time() or equiv
    time_created : int
    settings     : dict
    authority    : AuthorityEnum
    def __init__(self):
        self.user_id : int = 0
        self.name : str = "_invalid_"
        self.token : str = ''
        self.time_created : int = 0
        self.settings : dict = {}
        self.authority : AuthorityEnum = AuthorityEnum.GUEST
    ## Returns the User entry with the given id, or none if none is found
    @staticmethod
    def from_id(user_id : int) -> 'User | None':
        return None
    ## Creates a new user with the given name.
    @staticmethod
    def new_user(name : str) -> 'User':
        return User()
    ## Validates that the given name is valid for a User
    @staticmethod
    def is_name_valid(name : str) -> bool:
        return False
