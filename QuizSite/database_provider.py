
class DuplicateUserError(Exception):
    """A user field conflicts with an existing user record."""

    def __init__(self, field):
        super().__init__(f'Duplicate user {field}')
        self.field = field


class DatabaseProvider:
    def get_user_data(self, user_id : int) -> dict:
        """Returns user data as a dictionary. Throws ValueError if no record for given id.
        The dictionary keys will match those defined in the database schema."""
        raise NotImplementedError
    def get_quiz_data(self, quiz_id : int) -> dict:
        """Returns quiz data as a dictionary.Throws ValueError if no record for given id.
        The dictionary keys will match those defined in the database schema."""
        raise NotImplementedError
    def update_user_data(self, user_id : int, values : dict):
        """Updates user data. Throws ValueError if no record for given id.
        Keys in the given dictionary should match those defined in the
        database schema."""
        raise NotImplementedError
    def update_quiz_data(self, quiz_id : int, values : dict):
        """Updates quiz data. Throws ValueError if no record for given id.
        NOTE: This method does not update View/PracticePlay records.
              (To avoid concurrent database writes when a quiz is
               edited and it is viewed)
        Keys in the given dictionary should match those defined in the
        database schema."""
        raise NotImplementedError
    def new_user_data(self, data : dict) -> int:
        """Creates a new user record and returns its ID.
        Keys in the given dictionary should match those defined in the
        database schema."""
        raise NotImplementedError
    def new_quiz_data(self, data : dict) -> int:
        """Creates a new quiz record and returns its ID.
        Keys in the given dictionary should match those defined in the
        database schema."""
        raise NotImplementedError
    def increment_quiz_views(self, quiz_id : int):
        """Increments the view count of the given quiz ID.
        Throws ValueError if no record for given ID."""
        raise NotImplementedError
    def increment_quiz_practice_plays(self, quiz_id : int):
        """Increments the view count of the given quiz ID.
        Throws ValueError if no record for given ID."""
        raise NotImplementedError

    def transaction(self):
        """Return a context manager that commits writes or rolls them back."""
        raise NotImplementedError

    def close(self):
        raise NotImplementedError

    def get_user_by_name(self, name):
        raise NotImplementedError

    def get_user_by_token(self, digest, now):
        """Return the user only if the token is active at the given Unix timestamp."""
        raise NotImplementedError

    def list_quizzes_by_owner(self, owner_id : int):
        raise NotImplementedError

    def list_public_quizzes(self):
        raise NotImplementedError

    def filter_public_quizzes(self, filter_string : str):
        """Returns all public quizzes that contain the filter_string as a
        substring in their title or description."""
        raise NotImplementedError

    def update_account(self, user_id, name, password_hash, token, email):
        """Save account fields and clear session expiry if the token is cleared."""
        raise NotImplementedError

    def set_user_token(self, user_id, token, expires_at):
        """Store the token digest and its expiry together, or clear both on logout."""
        raise NotImplementedError

    def user_has_quizzes(self, user_id):
        raise NotImplementedError

    def delete_user(self, user_id):
        raise NotImplementedError

    def delete_quiz(self, quiz_id):
        raise NotImplementedError

    def get_user_by_email(self, email):
        raise NotImplementedError
