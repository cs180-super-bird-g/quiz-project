from init import *
from data_common import *

class DatabaseProvider:
    def __init__(self):
        pass
    def get_user_data(self, user_id : int) -> dict:
        """Returns user data as a dictionary. Throws ValueError if no record for given id.
        The dictionary keys will match those defined in the database schema."""
        return {}
    def get_quiz_data(self, quiz_id : int) -> dict:
        """Returns quiz data as a dictionary.Throws ValueError if no record for given id.
        The dictionary keys will match those defined in the database schema."""
        return {}
    def update_user_data(self, user_id : int, values : dict):
        """Updates user data. Throws ValueError if no record for given id.
        Keys in the given dictionary should match those defined in the
        database schema."""
        pass
    def update_quiz_data(self, quiz_id : int, values : dict):
        """Updates quiz data. Throws ValueError if no record for given id.
        NOTE: This method does not update View/PracticePlay records.
              (To avoid concurrent database writes when a quiz is
               edited and it is viewed)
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
    def increment_quiz_views(self, quiz_id : int):
        """Increments the view count of the given quiz ID.
        Throws ValueError if no record for given ID."""
        pass
    def increment_quiz_practice_plays(self, quiz_id : int):
        """Increments the view count of the given quiz ID.
        Throws ValueError if no record for given ID."""
        pass
