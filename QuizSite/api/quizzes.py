"""Quiz routes, response formatting, and owner access checks."""
import json
import time

from flask import Blueprint, jsonify

from .auth import current_user
from .common import APIError, read_body, transaction
from .validation import QUIZ_FIELDS, validate_quiz
from data_common import VisibilityEnum
from database import get_db

quizzes = Blueprint('quizzes', __name__, url_prefix='/api')


def quiz_response(quiz, summary=False):
    result = dict(quiz)
    if summary:
        result.pop('quiz_data')
    else:
        result['quiz_data'] = json.loads(result['quiz_data'])
    return result


def find_quiz(quiz_id, user=None, owner_required=False):
    quiz = get_db().execute('SELECT * FROM quizzes WHERE id = ?', (quiz_id,)).fetchone()
    if quiz is None:
        raise APIError('Quiz not found', 404)
    owns_quiz = user is not None and quiz['owner_id'] == user['id']
    if quiz['visibility'] == VisibilityEnum.PRIVATE and not owns_quiz:
        raise APIError('Quiz not found', 404)
    if owner_required and not owns_quiz:
        raise APIError('Only the owner can change this quiz', 403)
    return quiz


@quizzes.get('/quizzes')
def list_quizzes():
    rows = get_db().execute(
        'SELECT * FROM quizzes WHERE visibility = ? ORDER BY id',
        (VisibilityEnum.PUBLIC,),
    ).fetchall()
    return jsonify([quiz_response(quiz, summary=True) for quiz in rows])


@quizzes.get('/quizzes/<int:quiz_id>')
def get_quiz(quiz_id):
    user = current_user(required=False)
    quiz = find_quiz(quiz_id, user)
    return jsonify(quiz_response(quiz))


@quizzes.post('/quizzes')
@transaction
def create_quiz():
    user = current_user()
    body = read_body(QUIZ_FIELDS)
    validate_quiz(body, creating=True)
    timestamp = int(time.time())
    db = get_db()
    cursor = db.execute(
        '''INSERT INTO quizzes
           (title, description, owner_id, time_created, time_updated, visibility, quiz_data)
           VALUES (?, ?, ?, ?, ?, ?, ?)''',
        (
            body['title'],
            body.get('description', ''),
            user['id'],
            timestamp,
            timestamp,
            body.get('visibility', VisibilityEnum.PRIVATE),
            json.dumps(body.get('quiz_data', {'questions': []})),
        ),
    )
    return jsonify(quiz_response(find_quiz(cursor.lastrowid, user))), 201


@quizzes.patch('/quizzes/<int:quiz_id>')
@transaction
def edit_quiz(quiz_id):
    user = current_user()
    quiz = find_quiz(quiz_id, user, owner_required=True)
    body = read_body(QUIZ_FIELDS)
    validate_quiz(body)
    question_data = quiz['quiz_data']
    if 'quiz_data' in body:
        question_data = json.dumps(body['quiz_data'])
    get_db().execute(
        '''UPDATE quizzes
           SET title = ?, description = ?, visibility = ?, quiz_data = ?, time_updated = ?
           WHERE id = ?''',
        (
            body.get('title', quiz['title']),
            body.get('description', quiz['description']),
            body.get('visibility', quiz['visibility']),
            question_data,
            int(time.time()),
            quiz_id,
        ),
    )
    return jsonify(quiz_response(find_quiz(quiz_id, user)))


@quizzes.delete('/quizzes/<int:quiz_id>')
@transaction
def remove_quiz(quiz_id):
    user = current_user()
    find_quiz(quiz_id, user, owner_required=True)
    get_db().execute('DELETE FROM quizzes WHERE id = ?', (quiz_id,))
    return '', 204
