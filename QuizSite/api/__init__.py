"""Register the API routes and shared response handling."""
from flask import jsonify, request

from .accounts import accounts
from .common import APIError
from .quizzes import quizzes
from init import app

app.register_blueprint(accounts)
app.register_blueprint(quizzes)


@app.errorhandler(APIError)
def api_error(error):
    return jsonify(error=str(error)), error.status


@app.after_request
def prevent_auth_caching(response):
    if request.path.startswith('/api/auth/'):
        response.headers['Cache-Control'] = 'no-store'
    return response
