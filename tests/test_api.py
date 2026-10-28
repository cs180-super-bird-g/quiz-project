"""API integration tests use a fresh temporary SQLite file per test."""

from pathlib import Path
import sys
import tempfile
import unittest

# The application uses imports relative to the QuizSite directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'QuizSite'))

from main import app
from database import get_db

PASSWORD = 'example-password'


class APITest(unittest.TestCase):
    def setUp(self):
        # Keep test data separate from the application's normal database.
        self.temp = tempfile.TemporaryDirectory()
        self.previous_database = app.config.get('DATABASE')
        app.config.update(
            TESTING=True,
            DATABASE=str(Path(self.temp.name) / 'test.sqlite'),
        )
        self.client = app.test_client()

    def tearDown(self):
        if self.previous_database is None:
            app.config.pop('DATABASE', None)
        else:
            app.config['DATABASE'] = self.previous_database

        self.temp.cleanup()

    def register(self, name='alex'):
        """Create a test account and return its user information and token."""
        response = self.client.post(
            '/api/auth/register',
            json={'name': name, 'password': PASSWORD},
        )
        self.assertEqual(response.status_code, 201, response.get_json())
        return response.get_json()

    def headers(self, token):
        return {'Authorization': 'Bearer ' + token}

    def test_account_lifecycle_and_storage(self):
        """Register, log in, edit credentials, log out, and remove an account."""
        account = self.register()
        headers = self.headers(account['token'])
        self.assertEqual(set(account['user']), {'id', 'name', 'email', 'time_created'})

        # Secrets should be hashed in storage, and new accounts are normal users.
        with app.app_context():
            row = get_db().execute('SELECT * FROM users').fetchone()
            self.assertNotEqual(row['PasswordHash'], PASSWORD)
            self.assertTrue(row['PasswordHash'].startswith('$2b$'))
            self.assertNotEqual(row['Token'], account['token'])
            self.assertEqual(row['Authority'], 1)

        # Whitespace and capitalization cannot bypass username uniqueness.
        duplicate = self.client.post(
            '/api/auth/register',
            json={'name': ' ALEX ', 'password': PASSWORD},
        )
        self.assertEqual(duplicate.status_code, 409)

        session = self.client.get('/api/auth/me', headers=headers)
        self.assertEqual(session.status_code, 200)

        # A failed login must leave the existing session valid.
        failed_login = self.client.post(
            '/api/auth/login',
            json={'name': 'alex', 'password': 'wrong'},
        )
        self.assertEqual(failed_login.status_code, 401)

        session = self.client.get('/api/auth/me', headers=headers)
        self.assertEqual(session.status_code, 200)

        # A successful login replaces the previous token.
        login = self.client.post(
            '/api/auth/login',
            json={'name': 'ALEX', 'password': PASSWORD},
        )
        self.assertEqual(login.status_code, 200)
        self.assertEqual(login.headers['Cache-Control'], 'no-store')

        old_session = self.client.get('/api/auth/me', headers=headers)
        self.assertEqual(old_session.status_code, 401)
        headers = self.headers(login.json['token'])

        # Changing only the name keeps the session active.
        edited = self.client.patch(
            '/api/auth/me',
            headers=headers,
            json={'current_password': PASSWORD, 'name': 'new_name'},
        )
        self.assertEqual(edited.status_code, 200)
        self.assertEqual(edited.json['name'], 'new_name')

        # Changing the password invalidates that session.
        changed = self.client.patch(
            '/api/auth/me',
            headers=headers,
            json={
                'current_password': PASSWORD,
                'password': 'new-example-password',
            },
        )
        self.assertEqual(changed.status_code, 200)

        old_session = self.client.get('/api/auth/me', headers=headers)
        self.assertEqual(old_session.status_code, 401)

        # Log in with the updated credentials, then verify logout revokes access.
        credentials = {'name': 'new_name', 'password': 'new-example-password'}
        login = self.client.post('/api/auth/login', json=credentials)
        headers = self.headers(login.json['token'])

        logout = self.client.post('/api/auth/logout', headers=headers)
        self.assertEqual(logout.status_code, 204)

        old_session = self.client.get('/api/auth/me', headers=headers)
        self.assertEqual(old_session.status_code, 401)

        # Account removal should invalidate both the token and future logins.
        login = self.client.post('/api/auth/login', json=credentials)
        headers = self.headers(login.json['token'])

        removed = self.client.delete(
            '/api/auth/me',
            headers=headers,
            json={'current_password': credentials['password']},
        )
        self.assertEqual(removed.status_code, 204)
        self.assertEqual(removed.data, b'')

        old_session = self.client.get('/api/auth/me', headers=headers)
        self.assertEqual(old_session.status_code, 401)

        deleted_account_login = self.client.post('/api/auth/login', json=credentials)
        self.assertEqual(deleted_account_login.status_code, 401)

    def test_quiz_lifecycle_visibility_and_ownership(self):
        """Check quiz access as a visitor, another user, and the owner."""
        owner = self.register()
        owner_headers = self.headers(owner['token'])
        other_account = self.register('other')
        other_headers = self.headers(other_account['token'])

        questions = {
            'questions': [
                {
                    'keyword': 'choice',
                    'text': '2+2?',
                    'options': [{'text': '4', 'is_correct': True}],
                },
            ],
        }

        # New quizzes are private unless a visibility value is supplied.
        created = self.client.post(
            '/api/quizzes',
            headers=owner_headers,
            json={'title': 'Math', **questions},
        )
        self.assertEqual(created.status_code, 201, created.json)

        quiz = created.json
        path = f"/api/quizzes/{quiz['quiz_id']}"
        self.assertEqual(quiz['owner_id'], owner['user']['id'])
        self.assertEqual(quiz['questions'], questions['questions'])

        # Private quizzes are hidden from everyone except their owner.
        visitor_view = self.client.get(path)
        other_user_view = self.client.get(path, headers=other_headers)
        other_user_delete = self.client.delete(path, headers=other_headers)
        public_list = self.client.get('/api/quizzes')
        owner_view = self.client.get(path, headers=owner_headers)

        self.assertEqual(visitor_view.status_code, 404)
        self.assertEqual(other_user_view.status_code, 404)
        self.assertEqual(other_user_delete.status_code, 404)
        self.assertEqual(public_list.json, [])
        self.assertEqual(owner_view.status_code, 200)

        # The owner cannot remove their account while it still owns a quiz.
        blocked = self.client.delete(
            '/api/auth/me',
            headers=owner_headers,
            json={'current_password': PASSWORD},
        )
        self.assertEqual(blocked.status_code, 409)

        # Both unlisted (1) and public (2) quizzes can be read by visitors.
        # Only public quizzes appear in the list; neither allows non-owner edits.
        for visibility in (1, 2):
            with self.subTest(visibility=visibility):
                edited = self.client.patch(
                    path,
                    headers=owner_headers,
                    json={'visibility': visibility},
                )
                self.assertEqual(edited.status_code, 200)
                self.assertEqual(edited.json['questions'], questions['questions'])

                visitor_view = self.client.get(path)
                self.assertEqual(visitor_view.status_code, 200)

                unauthorized_edit = self.client.patch(
                    path,
                    headers=other_headers,
                    json={'title': 'Hijack'},
                )
                unauthorized_delete = self.client.delete(path, headers=other_headers)
                self.assertEqual(unauthorized_edit.status_code, 403)
                self.assertEqual(unauthorized_delete.status_code, 403)

                listing = self.client.get('/api/quizzes').json
                expected_count = 1 if visibility == 2 else 0
                self.assertEqual(len(listing), expected_count)
                if listing:
                    self.assertNotIn('questions', listing[0])

        # Add a tag directly because there is no tag API yet.
        with app.app_context():
            db = get_db()
            with db:
                db.execute(
                    'INSERT INTO tag_map VALUES (?, ?)',
                    ('math', quiz['quiz_id']),
                )

        # Deleting the quiz must also remove its tag entries.
        removed = self.client.delete(path, headers=owner_headers)
        self.assertEqual(removed.status_code, 204)

        missing_quiz = self.client.get(path, headers=owner_headers)
        self.assertEqual(missing_quiz.status_code, 404)

        with app.app_context():
            tag_count = get_db().execute('SELECT count(*) FROM tag_map').fetchone()[0]
            self.assertEqual(tag_count, 0)

        # Once the quiz is gone, the account can be removed too.
        removed_account = self.client.delete(
            '/api/auth/me',
            headers=owner_headers,
            json={'current_password': PASSWORD},
        )
        self.assertEqual(removed_account.status_code, 204)

    def test_validation_and_atomic_account_edits(self):
        """Reject invalid input without partially saving changes."""
        owner = self.register()
        headers = self.headers(owner['token'])
        self.register('taken')

        # A name conflict must roll back the password change in the same request.
        conflicting_edit = self.client.patch(
            '/api/auth/me',
            headers=headers,
            json={
                'current_password': PASSWORD,
                'name': 'taken',
                'password': 'new-example-password',
            },
        )
        self.assertEqual(conflicting_edit.status_code, 409)

        unchanged_user = self.client.get('/api/auth/me', headers=headers)
        self.assertEqual(unchanged_user.json['name'], 'alex')

        original_credentials = {'name': 'alex', 'password': PASSWORD}
        login = self.client.post('/api/auth/login', json=original_credentials)
        self.assertEqual(login.status_code, 200)

        # Registration rejects invalid shapes, short credentials, and extra fields.
        invalid_accounts = [
            [],
            {},
            {'name': 'a', 'password': PASSWORD},
            {'name': 'valid', 'password': 'short'},
            {'name': 'valid', 'password': PASSWORD, 'authority': 2},
        ]
        for body in invalid_accounts:
            with self.subTest(account_body=body):
                response = self.client.post('/api/auth/register', json=body)
                self.assertEqual(response.status_code, 400)

        malformed = self.client.post(
            '/api/auth/register',
            data='{',
            content_type='application/json',
        )
        self.assertEqual(malformed.status_code, 400)
        self.assertIn('error', malformed.json)

        # Missing, malformed, and unknown bearer tokens cannot authenticate.
        invalid_tokens = ('', 'Bearer', 'Basic x', 'Bearer nope', 'Bearer x y')
        for token in invalid_tokens:
            with self.subTest(authorization=token):
                response = self.client.get(
                    '/api/auth/me',
                    headers={'Authorization': token},
                )
                self.assertEqual(response.status_code, 401)

        login = self.client.post('/api/auth/login', json=original_credentials)
        headers = self.headers(login.json['token'])

        # Reject invalid quiz fields, including a malformed answer regex.
        invalid_quizzes = [
            {'title': ''},
            {'title': 'Math', 'visibility': True},
            {'title': 'Math', 'owner_id': 2},
            {
                'title': 'Math',
                'questions': [
                    {'keyword': 'response', 'text': 'Q', 'answers': ['[']},
                ],
            },
        ]
        for body in invalid_quizzes:
            with self.subTest(quiz_body=body):
                response = self.client.post(
                    '/api/quizzes',
                    headers=headers,
                    json=body,
                )
                self.assertEqual(response.status_code, 400)

        # None of the rejected requests should leave a quiz in the database.
        with app.app_context():
            quiz_count = get_db().execute('SELECT count(*) FROM Quizes').fetchone()[0]
            self.assertEqual(quiz_count, 0)

        anonymous_create = self.client.post('/api/quizzes', json={'title': 'Math'})
        self.assertEqual(anonymous_create.status_code, 401)

    def test_existing_scrypt_account_can_login_and_change_password(self):
        """Existing accounts remain usable and switch to bcrypt on password edit."""
        from werkzeug.security import generate_password_hash

        account = self.register()
        legacy_password = 'a' * 80
        with app.app_context():
            db = get_db()
            with db:
                db.execute(
                    'UPDATE Users SET PasswordHash = ? WHERE UserId = ?',
                    (generate_password_hash(legacy_password, method='scrypt'),
                     account['user']['id']),
                )

        login = self.client.post(
            '/api/auth/login',
            json={'name': 'alex', 'password': legacy_password},
        )
        self.assertEqual(login.status_code, 200)
        headers = self.headers(login.json['token'])

        changed = self.client.patch(
            '/api/auth/me',
            headers=headers,
            json={'current_password': legacy_password, 'password': PASSWORD},
        )
        self.assertEqual(changed.status_code, 200)
        self.assertEqual(
            self.client.get('/api/auth/me', headers=headers).status_code, 401
        )
        with app.app_context():
            stored = get_db().execute('SELECT PasswordHash FROM Users').fetchone()['PasswordHash']
            self.assertTrue(stored.startswith('$2b$'))

        login = self.client.post(
            '/api/auth/login', json={'name': 'alex', 'password': PASSWORD}
        )
        self.assertEqual(login.status_code, 200)

    def test_bcrypt_byte_limit_does_not_truncate_passwords(self):
        """Reject oversized new passwords, including multibyte Unicode input."""
        for password in ('a' * 73, '界' * 25):
            with self.subTest(password_bytes=len(password.encode('utf-8'))):
                rejected = self.client.post(
                    '/api/auth/register',
                    json={'name': 'alex', 'password': password},
                )
                self.assertEqual(rejected.status_code, 400)

        boundary_password = '界' * 24  # Exactly 72 UTF-8 bytes.
        created = self.client.post(
            '/api/auth/register',
            json={'name': 'alex', 'password': boundary_password},
        )
        self.assertEqual(created.status_code, 201)
        headers = self.headers(created.json['token'])

        # A longer password sharing the first 72 bytes must not authenticate.
        rejected_login = self.client.post(
            '/api/auth/login',
            json={'name': 'alex', 'password': boundary_password + 'x'},
        )
        self.assertEqual(rejected_login.status_code, 401)

        rejected_edit = self.client.patch(
            '/api/auth/me',
            headers=headers,
            json={'current_password': boundary_password, 'password': 'a' * 73},
        )
        self.assertEqual(rejected_edit.status_code, 400)
        self.assertEqual(
            self.client.get('/api/auth/me', headers=headers).status_code, 200
        )
        login = self.client.post(
            '/api/auth/login',
            json={'name': 'alex', 'password': boundary_password},
        )
        self.assertEqual(login.status_code, 200)


if __name__ == '__main__':
    unittest.main()
