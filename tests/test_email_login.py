"""Exercise the email-based flow used by the minimal reference page."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'QuizSite'))
from main import app
from database_functions import get_provider

PASSWORD = 'demo-password-123'


class EmailLoginTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.previous = {key: app.config.get(key) for key in ('DATABASE', 'TESTING')}
        app.config.update(TESTING=True, DATABASE=str(Path(self.temp.name) / 'test.sqlite'))
        self.client = app.test_client()

    def tearDown(self):
        for key, value in self.previous.items():
            if value is None:
                app.config.pop(key, None)
            else:
                app.config[key] = value
        self.temp.cleanup()

    def register(self, name='demo_user', email='demo@example.com'):
        response = self.client.post('/api/auth/register', json={
            'name': name, 'email': email, 'password': PASSWORD,
        })
        self.assertEqual(response.status_code, 201)
        return response.json

    def test_email_login_profile_edit_and_logout(self):
        account = self.register(email=' Demo@Example.com ')
        self.assertEqual(account['user']['email'], 'demo@example.com')
        login = self.client.post('/api/auth/login', json={
            'email': 'DEMO@example.com', 'password': PASSWORD,
        })
        self.assertEqual(login.status_code, 200)
        self.assertNotIn('Set-Cookie', login.headers)
        headers = {'Authorization': 'Bearer ' + login.json['token']}
        profile = self.client.get('/api/auth/me', headers=headers)
        self.assertEqual(profile.json, account['user'])
        self.assertEqual(set(profile.json), {'id', 'name', 'email', 'time_created'})

        # Other users can see a public profile, but not its email or credentials.
        public = self.client.get(f"/api/users/{account['user']['id']}")
        self.assertNotIn('email', public.json)
        self.assertNotIn('token', profile.json)
        self.assertNotIn('PasswordHash', profile.json)

        edited = self.client.patch('/api/auth/me', headers=headers, json={
            'name': 'edited_user', 'email': 'edited@example.com', 'current_password': PASSWORD,
        })
        self.assertEqual(edited.status_code, 200)
        self.assertEqual(edited.json['email'], 'edited@example.com')
        self.assertEqual(self.client.get('/api/auth/me', headers=headers).json, edited.json)
        with app.app_context():
            row = get_provider().get_user_by_email('edited@example.com')
            self.assertEqual(row['Name'], 'edited_user')
            self.assertIsNone(get_provider().get_user_by_email('demo@example.com'))

        logout = self.client.post('/api/auth/logout', headers=headers)
        self.assertEqual(logout.status_code, 204)
        self.assertEqual(self.client.get('/api/auth/me', headers=headers).status_code, 401)
        self.assertEqual(self.client.post('/api/auth/login', json={
            'email': 'edited@example.com', 'password': PASSWORD,
        }).status_code, 200)

    def test_conflicts_and_wrong_password_leave_session_unchanged(self):
        account = self.register()
        self.register('other_user', 'taken@example.com')
        headers = {'Authorization': 'Bearer ' + account['token']}
        for changes, status in [
            ({'email': 'TAKEN@example.com', 'current_password': PASSWORD}, 409),
            ({'email': 'invalid', 'current_password': PASSWORD}, 400),
            ({'email': 'new@example.com', 'current_password': 'wrong'}, 401),
        ]:
            with self.subTest(changes=changes):
                response = self.client.patch('/api/auth/me', headers=headers, json=changes)
                self.assertEqual(response.status_code, status)
                self.assertEqual(self.client.get('/api/auth/me', headers=headers).json, account['user'])
        for identity in ({'email': 'demo@example.com', 'name': 'demo_user'}, {}, {'email': ''}):
            response = self.client.post('/api/auth/login', json={**identity, 'password': PASSWORD})
            self.assertEqual(response.status_code, 400)

    def test_email_login_after_password_change(self):
        account = self.register()
        headers = {'Authorization': 'Bearer ' + account['token']}
        response = self.client.patch('/api/auth/me', headers=headers, json={
            'current_password': PASSWORD, 'password': 'new-password-1234',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get('/api/auth/me', headers=headers).status_code, 401)
        self.assertEqual(self.client.post('/api/auth/login', json={
            'email': 'demo@example.com', 'password': PASSWORD,
        }).status_code, 401)
        self.assertEqual(self.client.post('/api/auth/login', json={
            'email': 'demo@example.com', 'password': 'new-password-1234',
        }).status_code, 200)

    def test_reference_page_is_available_without_credentials(self):
        page = self.client.get('/api-demo')
        self.assertEqual(page.status_code, 200)
        self.assertIn(b'id="login-form"', page.data)
        self.assertIn(b'id="edit-form"', page.data)
        self.assertNotIn(PASSWORD.encode(), page.data)
        self.assertIn(b'id="quiz-form"', page.data)
        self.assertIn(b'id="quizzes-button"', page.data)
        with self.client.get('/static/quiz_demo.js') as script:
            self.assertEqual(script.status_code, 200)
        with self.client.get('/static/auth_demo.js') as script:
            self.assertEqual(script.status_code, 200)


if __name__ == '__main__':
    unittest.main()
