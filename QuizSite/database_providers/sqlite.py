"""SQLite implementation of the database provider interface."""

from contextlib import contextmanager
import json
from pathlib import Path
import sqlite3

from data_common import AuthorityEnum, VisibilityEnum
from database_provider import DatabaseProvider, DuplicateUserError

SCHEMA_DIRECTORY = Path(__file__).resolve().parents[2] / 'sql-def'


def raise_user_conflict(error):
    message = str(error).lower()
    if 'users.name' in message:
        raise DuplicateUserError('name') from error
    if 'users.email' in message:
        raise DuplicateUserError('email') from error
    raise error


class SqliteProvider(DatabaseProvider):
    def __init__(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute('PRAGMA foreign_keys = ON')
        try:
            self.initialize_schema()
        except Exception:
            self.connection.close()
            raise

    def close(self):
        self.connection.close()

    def initialize_schema(self):
        columns = {row['name'] for row in self.connection.execute('PRAGMA table_info(Users)')}
        if columns and 'UserId' not in columns:
            raise RuntimeError('Unsupported Users schema: expected a UserId column')
        for name in ('users.sql', 'quizes.sql'):
            self.connection.executescript((SCHEMA_DIRECTORY / name).read_text())
        with self.transaction():
            # Read the columns under the write lock so concurrent opens migrate once.
            columns = {row['name'] for row in self.connection.execute('PRAGMA table_info(Users)')}
            if 'Token' not in columns:
                self.connection.execute("ALTER TABLE Users ADD COLUMN Token TEXT NOT NULL DEFAULT ''")
            if 'Email' not in columns:
                self.connection.execute("ALTER TABLE Users ADD COLUMN Email TEXT NOT NULL DEFAULT ''")
            if 'TokenExpiresAt' not in columns:
                self.connection.execute('ALTER TABLE Users ADD COLUMN TokenExpiresAt INTEGER NOT NULL DEFAULT 0')
            self.connection.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS users_email ON Users(Email COLLATE NOCASE) WHERE Email != ''"
            )
            self.connection.execute(
                'CREATE UNIQUE INDEX IF NOT EXISTS users_name ON Users(Name COLLATE NOCASE)'
            )
            self.connection.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS users_token ON Users(Token) WHERE Token != ''"
            )

    @contextmanager
    def transaction(self):
        """Model writes can join the transaction already opened by an API route."""
        if self.connection.in_transaction:
            yield
        else:
            with self.connection:
                self.connection.execute('BEGIN IMMEDIATE')
                yield

    def user_row(self, row):
        if row is None:
            return None
        data = dict(row)
        data['Settings'] = json.loads(data['Settings'])
        data['Authority'] = AuthorityEnum(data['Authority'])
        return data

    def quiz_row(self, row):
        if row is None:
            return None
        data = dict(row)
        data['QuizData'] = json.loads(data['QuizData'])
        data['Visibility'] = VisibilityEnum(data['Visibility'])
        return data

    def get_user_data(self, user_id):
        data = self.user_row(self.connection.execute(
            'SELECT * FROM Users WHERE UserId = ?', (user_id,)
        ).fetchone())
        if data is None:
            raise ValueError('User not found')
        return data

    def get_user_by_name(self, name):
        return self.user_row(self.connection.execute(
            'SELECT * FROM Users WHERE Name = ? COLLATE NOCASE', (name,)
        ).fetchone())

    def get_user_by_email(self, email):
        return self.user_row(self.connection.execute(
            "SELECT * FROM Users WHERE Email = ? COLLATE NOCASE AND Email != ''", (email,)
        ).fetchone())

    def get_user_by_token(self, digest, now):
        return self.user_row(self.connection.execute(
            "SELECT * FROM Users WHERE Token = ? AND Token != '' AND TokenExpiresAt > ?",
            (digest, now),
        ).fetchone())

    def get_quiz_data(self, quiz_id):
        data = self.quiz_row(self.connection.execute(
            'SELECT * FROM Quizes WHERE QuizId = ?', (quiz_id,)
        ).fetchone())
        if data is None:
            raise ValueError('Quiz not found')
        return data

    # Consider refactoring these 2 methods to return a list of IDs instead.
    def list_public_quizzes(self):
        rows = self.connection.execute(
            'SELECT * FROM Quizes WHERE Visibility = ? ORDER BY QuizId',
            (VisibilityEnum.PUBLIC,),
        ).fetchall()
        return [self.quiz_row(row) for row in rows]

    def list_quizzes_by_owner(self,owner_id : int):
        rows = self.connection.execute(
            'SELECT * FROM Quizes WHERE OwnerId = ? ORDER BY QuizId',
            (owner_id,),
        ).fetchall()
        return [self.quiz_row(row) for row in rows]

    def filter_public_quizzes(self, filter_string : str):
        filter_string = f"%{filter_string}%"
        rows = self.connection.execute(
            'SELECT * FROM Quizes WHERE Visibility = ? AND (Title LIKE ? OR Description LIKE ?) ORDER BY QuizId',
            (int(VisibilityEnum.PUBLIC), filter_string, filter_string),
        ).fetchall()
        return [self.quiz_row(row) for row in rows]

    def next_id(self, table, column):
        # Names here come only from the two fixed call sites below.
        next_id = self.connection.execute(
            f'SELECT COALESCE(MAX({column}), 0) + 1 FROM {table}'
        ).fetchone()[0]
        has_sequence = self.connection.execute(
            "SELECT 1 FROM sqlite_master WHERE name = 'sqlite_sequence'"
        ).fetchone()
        if has_sequence:
            sequence = self.connection.execute(
                'SELECT seq FROM sqlite_sequence WHERE name = ?', (table,)
            ).fetchone()
            if sequence:
                next_id = max(next_id, sequence[0] + 1)
        return next_id

    def new_user_data(self, data):
        try:
            with self.transaction():
                # Explicit IDs also support INT IDENTITY SQLite tables.
                user_id = self.next_id('Users', 'UserId')
                self.connection.execute(
                    '''INSERT INTO Users
                       (UserId, Name, Email, PasswordHash, TimeCreated, Settings, Authority)
                       VALUES (:UserId, :Name, :Email, :PasswordHash, :TimeCreated, :Settings, :Authority)''',
                    {'Email': '', **data, 'UserId': user_id},
                )
        except sqlite3.IntegrityError as error:
            raise_user_conflict(error)
        return user_id

    def new_quiz_data(self, data):
        with self.transaction():
            quiz_id = self.next_id('Quizes', 'QuizId')
            self.connection.execute(
                '''INSERT INTO Quizes (QuizId, Title, Description, OwnerId, TimeCreated,
                   TimeUpdated, Visibility, Views, PracticePlays, QuizData)
                   VALUES (:QuizId, :Title, :Description, :OwnerId, :TimeCreated,
                   :TimeUpdated, :Visibility, :Views, :PracticePlays, :QuizData)''',
                {**data, 'QuizId': quiz_id},
            )
        return quiz_id

    def update_user_data(self, user_id, values):
        with self.transaction():
            self.connection.execute(
                '''UPDATE Users SET Name = :Name, Settings = :Settings,
                   Authority = :Authority WHERE UserId = :UserId''',
                {**values, 'UserId': user_id},
            )

    def update_account(self, user_id, name, password_hash, token, email):
        try:
            with self.transaction():
                self.connection.execute(
                    """UPDATE Users SET Name = :name, PasswordHash = :password_hash,
                       Token = :token, Email = :email,
                       TokenExpiresAt = CASE WHEN :token = '' THEN 0 ELSE TokenExpiresAt END
                       WHERE UserId = :user_id""",
                    {'name': name, 'password_hash': password_hash, 'token': token,
                     'email': email, 'user_id': user_id},
                )
        except sqlite3.IntegrityError as error:
            raise_user_conflict(error)

    def set_user_token(self, user_id, token, expires_at):
        with self.transaction():
            self.connection.execute(
                'UPDATE Users SET Token = ?, TokenExpiresAt = ? WHERE UserId = ?',
                (token, expires_at, user_id),
            )

    def user_has_quizzes(self, user_id):
        return self.connection.execute(
            'SELECT 1 FROM Quizes WHERE OwnerId = ? LIMIT 1', (user_id,)
        ).fetchone() is not None

    def delete_user(self, user_id):
        with self.transaction():
            self.connection.execute('DELETE FROM Users WHERE UserId = ?', (user_id,))

    def update_quiz_data(self, quiz_id, values):
        with self.transaction():
            self.connection.execute(
                '''UPDATE Quizes SET Title = :Title, Description = :Description,
                   OwnerId = :OwnerId, TimeUpdated = :TimeUpdated, Visibility = :Visibility,
                   QuizData = :QuizData WHERE QuizId = :QuizId''',
                {**values, 'QuizId': quiz_id},
            )

    def delete_quiz(self, quiz_id):
        with self.transaction():
            self.connection.execute('DELETE FROM tag_map WHERE quiz_id = ?', (quiz_id,))
            self.connection.execute('DELETE FROM Quizes WHERE QuizId = ?', (quiz_id,))

    def increment_quiz_views(self, quiz_id):
        with self.transaction():
            cursor = self.connection.execute(
                'UPDATE Quizes SET Views = Views + 1 WHERE QuizId = ?', (quiz_id,)
            )
            if cursor.rowcount == 0:
                raise ValueError('Quiz not found')

    def increment_quiz_practice_plays(self, quiz_id):
        with self.transaction():
            cursor = self.connection.execute(
                'UPDATE Quizes SET PracticePlays = PracticePlays + 1 WHERE QuizId = ?', (quiz_id,)
            )
            if cursor.rowcount == 0:
                raise ValueError('Quiz not found')
