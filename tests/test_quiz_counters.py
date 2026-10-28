"""API access checks and persistence for Ruben's existing counter queries."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'QuizSite'))
from main import app
from data_quiz import Quiz


class QuizCounterTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.previous = {key: app.config.get(key) for key in ('DATABASE', 'TESTING')}
        app.config.update(TESTING=True, DATABASE=str(Path(self.temp.name) / 'test.sqlite'))
        self.client = app.test_client()
        self.owner = self.register('owner')
        self.other = self.register('other')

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
        return {'Authorization': 'Bearer ' + response.json['token']}

    def create_quiz(self, visibility):
        response = self.client.post('/api/quizzes', headers=self.owner, json={
            'title': 'Counter test', 'visibility': visibility,
        })
        self.assertEqual(response.status_code, 201)
        return response.json['quiz_id']

    def test_public_and_unlisted_counters_are_shared_with_models(self):
        for visibility in (1, 2):
            with self.subTest(visibility=visibility):
                quiz_id = self.create_quiz(visibility)
                path = f'/api/quizzes/{quiz_id}'

                # Ordinary reads do not increment counters accidentally.
                self.assertEqual(self.client.get(path).json['views'], 0)
                view = self.client.post(path + '/views')
                self.assertEqual(view.status_code, 200)
                self.assertEqual(view.json, {
                    'quiz_id': quiz_id, 'views': 1, 'practice_plays': 0,
                })
                practice = self.client.post(path + '/practice-plays', headers=self.other)
                self.assertEqual(practice.status_code, 200)
                self.assertEqual(practice.json['practice_plays'], 1)
                self.assertEqual(practice.json['views'], 1)

                # Each POST records one event; the API and model see the same values.
                self.client.post(path + '/views')
                with app.app_context():
                    quiz = Quiz.from_id(quiz_id)
                    self.assertEqual((quiz.views, quiz.practice_plays), (2, 1))

                self.client.patch(path, headers=self.owner, json={'title': 'Edited'})
                fetched = self.client.get(path).json
                self.assertEqual((fetched['views'], fetched['practice_plays']), (2, 1))

    def test_private_missing_and_invalid_token_requests_do_not_increment(self):
        quiz_id = self.create_quiz(0)
        path = f'/api/quizzes/{quiz_id}'
        for suffix in ('views', 'practice-plays'):
            with self.subTest(counter=suffix):
                self.assertEqual(self.client.post(path + '/' + suffix).status_code, 404)
                self.assertEqual(self.client.post(
                    path + '/' + suffix, headers=self.other,
                ).status_code, 404)
                self.assertEqual(self.client.post(
                    path + '/' + suffix, headers={'Authorization': 'Bearer invalid'},
                ).status_code, 401)
                self.assertEqual(self.client.post(
                    '/api/quizzes/999999/' + suffix, headers=self.owner,
                ).status_code, 404)

        with app.app_context():
            quiz = Quiz.from_id(quiz_id)
            self.assertEqual((quiz.views, quiz.practice_plays), (0, 0))

        self.assertEqual(self.client.post(path + '/views', headers=self.owner).status_code, 200)
        self.assertEqual(self.client.post(path + '/practice-plays', headers=self.owner).status_code, 200)
        with app.app_context():
            quiz = Quiz.from_id(quiz_id)
            self.assertEqual((quiz.views, quiz.practice_plays), (1, 1))


if __name__ == '__main__':
    unittest.main()
