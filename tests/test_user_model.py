"""Check the account API's model boundary without a SQLite database."""
from contextlib import nullcontext
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'QuizSite'))

from flask import g
from main import app
from api.auth import current_user, token_hash
from data_common import AuthorityEnum
from data_user import User
from database_provider import DatabaseProvider, DuplicateUserError
import password


class UserModelTest(unittest.TestCase):
    def setUp(self):
        # A provider double proves the HTTP layer needs no SQLite connection.
        self.provider = Mock(spec=DatabaseProvider)
        self.provider.transaction.side_effect = nullcontext
        self.record = {
            'UserId': 7,
            'Name': 'model_user',
            'Email': 'model@example.com',
            'PasswordHash': password.hashPass('example-password'),
            'Token': token_hash('test-token'),
            'TimeCreated': 1,
            'Settings': {},
            'Authority': AuthorityEnum.USER,
        }
        self.provider.get_user_by_token.return_value = self.record
        self.provider.get_user_by_name.return_value = self.record
        self.provider.get_user_data.return_value = self.record
        self.context = app.app_context()
        self.context.push()
        g.database_provider = self.provider
        self.addCleanup(self.context.pop)
        self.client = app.test_client()
        self.headers = {'Authorization': 'Bearer test-token'}

    def test_authentication_returns_user_and_profiles_hide_credentials(self):
        with app.test_request_context(headers=self.headers):
            user = current_user()
            self.assertIsInstance(user, User)
            self.assertEqual(user.user_id, 7)

        account = self.client.get('/api/auth/me', headers=self.headers)
        public = self.client.get('/api/users/7')
        self.assertEqual(account.status_code, 200)
        self.assertEqual(public.status_code, 200)
        self.assertEqual(set(account.json), {'id', 'name', 'email', 'time_created'})
        self.assertEqual(set(public.json), {'id', 'name', 'time_created'})

    def test_provider_conflict_becomes_http_conflict(self):
        # The route handles a provider-independent error for either unique field.
        for field, message in (('name', 'Username already taken'),
                               ('email', 'Email already taken')):
            with self.subTest(field=field):
                self.provider.update_account.side_effect = DuplicateUserError(field)
                response = self.client.patch('/api/auth/me', headers=self.headers, json={
                    'current_password': 'example-password', 'name': 'edited_user',
                })
                self.assertEqual(response.status_code, 409)
                self.assertEqual(response.json['error'], message)

        # Failed model writes must not update the in-memory account either.
        user = User.from_id(7)
        with self.assertRaises(DuplicateUserError):
            user.update_account('edited_user', 'other@example.com')
        self.assertEqual(user.name, 'model_user')
        self.assertEqual(user.email, 'model@example.com')

    def test_malformed_password_is_bad_request_without_writes(self):
        for value in (None, '', 123, []):
            with self.subTest(password=value):
                response = self.client.patch('/api/auth/me', headers=self.headers, json={
                    'current_password': value, 'name': 'edited_user',
                })
                self.assertEqual(response.status_code, 400)
        self.provider.update_account.assert_not_called()


if __name__ == '__main__':
    unittest.main()
