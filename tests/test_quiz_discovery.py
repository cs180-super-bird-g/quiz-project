"""Discovery access rules and revocation shared by browser/API logout."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'QuizSite'))
from main import app
from api.auth import token_hash


class DiscoveryTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.previous = {key: app.config.get(key) for key in ('DATABASE', 'TESTING')}
        app.config.update(DATABASE=str(Path(self.temp.name) / 'test.sqlite'), TESTING=True)
        self.client = app.test_client()
        self.token = self.register('owner')
        self.headers = {'Authorization': 'Bearer ' + self.token}

    def tearDown(self):
        for key, value in self.previous.items():
            if value is None:
                app.config.pop(key, None)
            else:
                app.config[key] = value
        self.temp.cleanup()

    def register(self, name):
        response = self.client.post('/api/auth/register', json={
            'name': name, 'password': 'example-password',
        })
        self.assertEqual(response.status_code, 201)
        return response.json['token']

    def quiz(self, token, visibility, title='Matching quiz', description=''):
        response = self.client.post('/api/quizzes',
            headers={'Authorization': 'Bearer ' + token},
            json={'title': title, 'description': description, 'visibility': visibility,
                  'questions': []})
        self.assertEqual(response.status_code, 201)
        return response.json['quiz_id']

    def test_owner_list_is_private_and_ignores_client_owner_id(self):
        ids = [self.quiz(self.token, visibility) for visibility in (0, 1, 2)]
        other = self.register('other')
        self.quiz(other, 0)
        self.assertEqual(self.client.get('/api/quizzes/mine').status_code, 401)
        response = self.client.get('/api/quizzes/mine?owner_id=2', headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual([quiz['quiz_id'] for quiz in response.json], ids)
        self.assertTrue(all('questions' not in quiz for quiz in response.json))
        empty = self.register('empty')
        self.assertEqual(self.client.get('/api/quizzes/mine', headers={
            'Authorization': 'Bearer ' + empty}).json, [])

    def test_public_search_title_description_and_visibility(self):
        public = self.quiz(self.token, 2)
        description = self.quiz(self.token, 2, title='Other', description='matching description')
        for visibility in (0, 1):
            self.quiz(self.token, visibility)
        response = self.client.get('/api/quizzes?q=matching')
        self.assertEqual(response.status_code, 200)
        self.assertEqual([quiz['quiz_id'] for quiz in response.json], [public, description])
        self.assertTrue(all('questions' not in quiz for quiz in response.json))
        self.assertEqual(self.client.get('/api/quizzes?q=missing').json, [])
        self.assertEqual(self.client.get('/api/quizzes?q=').json,
                         self.client.get('/api/quizzes').json)
        self.assertEqual(self.client.get('/api/quizzes', query_string={'q': 'x' * 201}).status_code, 400)

    def test_browser_logout_requires_confirmation_and_revokes_bearer(self):
        self.client.set_cookie('auth', self.token)
        page = self.client.get('/logout')
        self.assertEqual(page.status_code, 200)
        self.assertEqual(page.headers['Cache-Control'], 'no-store')
        # GET and forged POST must leave the session valid.
        for value in ('wrong', '不正'):
            self.assertEqual(self.client.post('/logout', data={'csrf_token': value}).status_code, 403)
        self.assertEqual(self.client.get('/api/auth/me', headers=self.headers).status_code, 200)
        response = self.client.post('/logout', data={'csrf_token': token_hash('logout:' + self.token)})
        self.assertEqual(response.status_code, 302)
        self.assertIsNone(self.client.get_cookie('auth'))
        self.assertEqual(self.client.get('/api/auth/me', headers=self.headers).status_code, 401)

    def test_api_logout_clears_cookie_and_revokes_token(self):
        self.client.set_cookie('auth', self.token)
        response = self.client.post('/api/auth/logout', headers=self.headers)
        self.assertEqual(response.status_code, 204)
        self.assertIsNone(self.client.get_cookie('auth'))
        self.assertEqual(self.client.get('/api/auth/me', headers=self.headers).status_code, 401)

    def test_session_expires_for_bearer_and_browser(self):
        registered_at = 1_800_000_000
        with patch('data_user.time', return_value=registered_at) as clock:
            token = self.register('expiring_owner')
            headers = {'Authorization': 'Bearer ' + token}
            self.client.set_cookie('auth', token)
            quiz_id = self.quiz(token, 0)
            page = f'/view_quiz/{quiz_id}'

            # Profile edits keep the original expiry.
            clock.return_value = registered_at + 24 * 60 * 60 - 1
            edit = self.client.patch('/api/auth/me', headers=headers, json={
                'current_password': 'example-password', 'name': 'edited_owner',
            })
            self.assertEqual(edit.status_code, 200)
            self.assertEqual(self.client.get(page).status_code, 200)

            clock.return_value += 1
            self.assertEqual(self.client.get('/api/auth/me', headers=headers).status_code, 401)
            self.assertEqual(self.client.get(page).status_code, 404)

            login = self.client.post('/api/auth/login', json={
                'name': 'edited_owner', 'password': 'example-password',
            })
            self.assertEqual(login.status_code, 200)
            fresh_token = login.json['token']
            self.client.set_cookie('auth', fresh_token)
            self.assertEqual(self.client.get(page).status_code, 200)
            self.assertEqual(self.client.get('/api/auth/me', headers={
                'Authorization': 'Bearer ' + fresh_token,
            }).status_code, 200)
            self.assertEqual(self.client.get('/api/auth/me', headers=headers).status_code, 401)
