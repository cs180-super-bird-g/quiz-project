"""Check that the shared models and the HTTP API share storage and JSON."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'QuizSite'))
sys.path.insert(0, str(ROOT))

from main import app
from api.auth import token_hash
from database import get_db, Quiz, User
from database_functions import get_provider
from testdir.test_data import get_test_data_quiz1
from werkzeug.security import generate_password_hash


class DatabaseIntegrationTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.previous_config = {key: app.config.get(key) for key in ('DATABASE', 'TESTING')}
        self.path = str(Path(self.temp.name) / 'shared.sqlite')
        app.config.update(TESTING=True, DATABASE=self.path)
        self.client = app.test_client()

    def tearDown(self):
        for key, value in self.previous_config.items():
            if value is None:
                app.config.pop(key, None)
            else:
                app.config[key] = value
        self.temp.cleanup()

    def register(self):
        response = self.client.post('/api/auth/register', json={
            'name': 'model_user', 'password': 'example-password',
        })
        self.assertEqual(response.status_code, 201)
        return response.json

    def test_api_and_model_round_trip(self):
        account = self.register()
        headers = {'Authorization': 'Bearer ' + account['token']}
        questions = [
            {'keyword': 'choice', 'text': '2+2?', 'time': 30, 'value': 5,
             'options': [{'text': '4', 'is_correct': True}]},
            {'keyword': 'response', 'text': '3+3?', 'answers': ['^6$'], 'time': 20},
        ]
        created = self.client.post('/api/quizzes', headers=headers, json={
            'title': 'Shared quiz', 'visibility': 2, 'questions': questions,
        })
        self.assertEqual(created.status_code, 201)
        quiz_id = created.json['quiz_id']
        path = f'/api/quizzes/{quiz_id}'

        # An API-created record must be readable through both User and Quiz models.
        with app.app_context():
            user = User.from_id(account['user']['id'])
            self.assertEqual(user.name, 'model_user')
            user.settings = {'theme': 'dark'}
            user.update_record()
            self.assertEqual(User.from_id(user.user_id).settings, {'theme': 'dark'})

            quiz = Quiz.from_id(quiz_id)
            self.assertEqual(json.loads(quiz.to_json()), created.json)
            parsed = Quiz.from_json(json.dumps(created.json))
            self.assertEqual(json.loads(parsed.to_json()), created.json)
            quiz.title = 'Edited through model'
            quiz.add_view()
            quiz.add_practice_play()
            quiz.update_record()

        fetched = self.client.get(path).json
        self.assertEqual(fetched['title'], 'Edited through model')
        self.assertEqual(fetched['questions'], questions)
        self.assertEqual((fetched['views'], fetched['practice_plays']), (1, 1))

        # Replacing questions through the API must replace, not append, model data.
        edited = self.client.patch(path, headers=headers, json={'questions': questions[:1]})
        self.assertEqual(edited.status_code, 200)
        with app.app_context():
            quiz = Quiz.from_id(quiz_id)
            self.assertEqual(len(quiz.questions), 1)
            self.assertEqual(quiz.questions[0].to_dict(), questions[0])
            self.assertEqual((quiz.views, quiz.practice_plays), (1, 1))

        # The sample quiz can be posted without renaming its question fields.
        dummy = json.loads(get_test_data_quiz1().to_json())
        payload = {key: dummy[key] for key in ('title', 'description', 'visibility', 'questions')}
        response = self.client.post('/api/quizzes', headers=headers, json=payload)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json['questions'], dummy['questions'])

        # Unknown request fields must be rejected rather than silently dropped.
        rejected = self.client.patch(path, headers=headers, json={'quiz_data': {'questions': []}})
        self.assertEqual(rejected.status_code, 400)

    def test_model_created_account_and_quiz_are_available_to_api(self):
        with app.app_context():
            user = User.new_user('from_model', 'example-password')
            quiz = Quiz.new_quiz('Model-created quiz', user.user_id)
            quiz_id = quiz.quiz_id
            user_id = user.user_id

        login = self.client.post('/api/auth/login', json={
            'name': 'from_model', 'password': 'example-password',
        })
        self.assertEqual(login.status_code, 200)
        self.assertEqual(login.json['user']['id'], user_id)
        headers = {'Authorization': 'Bearer ' + login.json['token']}
        response = self.client.get(f'/api/quizzes/{quiz_id}', headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['title'], 'Model-created quiz')

    def test_existing_database_gains_token_support(self):
        # Start with a shared schema without a Token column or name index.
        connection = sqlite3.connect(self.path)
        connection.executescript('''
            CREATE TABLE Users (UserId INT IDENTITY PRIMARY KEY, Name TEXT NOT NULL,
                PasswordHash TEXT NOT NULL, TimeCreated INT, Settings TEXT, Authority INT);
            CREATE TABLE Quizes (QuizId INT IDENTITY PRIMARY KEY, Title TEXT NOT NULL,
                Description TEXT NOT NULL, OwnerId INT, TimeCreated INT, TimeUpdated INT,
                Visibility INT, Views INT, PracticePlays INT, QuizData TEXT,
                FOREIGN KEY (OwnerId) REFERENCES Users(UserId));
        ''')
        connection.execute('INSERT INTO Users VALUES (?, ?, ?, ?, ?, ?)',
                           (42, 'existing', generate_password_hash('example-password'), 1, '{}', 1))
        connection.commit()
        connection.close()

        response = self.client.post('/api/auth/login', json={
            'name': 'EXISTING', 'password': 'example-password',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['user']['id'], 42)
        self.assertEqual(self.register()['user']['id'], 43)

    def test_old_sessions_require_login_after_upgrade(self):
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute("""CREATE TABLE Users (
                UserId INTEGER PRIMARY KEY, Name TEXT NOT NULL, Email TEXT NOT NULL DEFAULT '',
                PasswordHash TEXT NOT NULL, Token TEXT NOT NULL DEFAULT '',
                TimeCreated INTEGER NOT NULL, Settings TEXT NOT NULL, Authority INTEGER NOT NULL
            )""")
            connection.execute(
                "INSERT INTO Users VALUES (42, 'existing', '', ?, ?, 1, '{}', 1)",
                (generate_password_hash('example-password'), token_hash('old-session')),
            )

        old_session = {'Authorization': 'Bearer old-session'}
        self.assertEqual(self.client.get('/api/auth/me', headers=old_session).status_code, 401)
        login = self.client.post('/api/auth/login', json={
            'name': 'existing', 'password': 'example-password',
        })
        self.assertEqual(login.status_code, 200)
        self.assertEqual(login.json['user']['id'], 42)
        self.assertEqual(self.client.get('/api/auth/me', headers={
            'Authorization': 'Bearer ' + login.json['token'],
        }).status_code, 200)

    def test_provider_transactions_and_context_isolation(self):
        account = self.register()
        with app.app_context():
            first = get_provider()
            with self.assertRaises(RuntimeError):
                with first.transaction():
                    Quiz.new_quiz('Must roll back', account['user']['id'])
                    raise RuntimeError('Abort all model writes')
            self.assertEqual(get_db().execute('SELECT COUNT(*) FROM Quizes').fetchone()[0], 0)
        with app.app_context():
            self.assertIsNot(get_provider(), first)
            self.assertEqual(User.from_id(account['user']['id']).name, 'model_user')
        with self.assertRaises(sqlite3.ProgrammingError):
            first.connection.execute('SELECT 1')


if __name__ == '__main__':
    unittest.main()
