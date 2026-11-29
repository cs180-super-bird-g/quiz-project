"""Exercise the API over HTTP against an isolated temporary database."""
import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'QuizSite'))
from main import app
from werkzeug.serving import make_server


class HTTPFlowTest(unittest.TestCase):
    def test_login_quiz_edit_delete_and_logout(self):
        previous = {key: app.config.get(key) for key in ('DATABASE', 'TESTING')}
        with tempfile.TemporaryDirectory() as directory:
            app.config.update(DATABASE=str(Path(directory) / 'http.sqlite'), TESTING=True)
            server = make_server('127.0.0.1', 0, app)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            base = f'http://127.0.0.1:{server.server_port}'

            def request(method, path, expected, body=None, token=None):
                headers = {'Content-Type': 'application/json'}
                if token:
                    headers['Authorization'] = 'Bearer ' + token
                data = json.dumps(body).encode() if body is not None else None
                try:
                    response = urlopen(Request(base + path, data=data, headers=headers,
                                               method=method), timeout=5)
                except HTTPError as error:
                    response = error
                with response:
                    self.assertEqual(response.status, expected)
                    content = response.read()
                    return json.loads(content) if content else None

            try:
                credentials = {'name': 'http_user', 'email': 'http@example.com',
                               'password': 'http-password-123'}
                request('POST', '/api/auth/register', 201, credentials)
                login = request('POST', '/api/auth/login', 200,
                                {key: credentials[key] for key in ('email', 'password')})
                token = login['token']
                request('GET', '/api/auth/me', 200, token=token)
                quiz = request('POST', '/api/quizzes', 201,
                               {'title': 'HTTP quiz', 'visibility': 0, 'questions': []}, token)
                path = f"/api/quizzes/{quiz['quiz_id']}"
                request('GET', path, 404)  # Visitors cannot read a private quiz.
                edited = request('PATCH', path, 200, {'title': 'Edited HTTP quiz'}, token)
                self.assertEqual(edited['title'], 'Edited HTTP quiz')
                request('DELETE', path, 204, token=token)
                request('GET', path, 404, token=token)
                request('POST', '/api/auth/logout', 204, token=token)
                request('GET', '/api/auth/me', 401, token=token)
            finally:
                server.shutdown()
                thread.join(timeout=5)
                server.server_close()
                for key, value in previous.items():
                    if value is None:
                        app.config.pop(key, None)
                    else:
                        app.config[key] = value
