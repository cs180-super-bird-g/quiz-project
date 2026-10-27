from init import *
from data_common import *

class DatabaseProvider:
    def __init__(self):
        pass
    def get_user_data(self, user_id : int) -> dict:
        """Returns user data as a dictionary.
        The dictionary keys will match those defined in the database schema."""
        return {}
    def get_quiz_data(self, quiz_id : int) -> dict:
        """Returns quiz data as a dictionary.
        The dictionary keys will match those defined in the database schema."""
        return {}
    def update_user_data(self, user_id : int, values : dict):
        """Updates user data.
        Keys in the given dictionary should match those defined in the
        database schema."""
        pass
    def update_quiz_data(self, quiz_id : int, values : dict):
        """Updates quiz data.
        Keys in the given dictionary should match those defined in the
        database schema."""
        pass
    def new_user_data(self, data : dict) -> int:
        """Creates a new user record and returns its ID.
        Keys in the given dictionary should match those defined in the
        database schema."""
        return 0
    def new_quiz_data(self, data : dict) -> int:
        """Creates a new quiz record and returns its ID.
        Keys in the given dictionary should match those defined in the
        database schema."""
        return 0
