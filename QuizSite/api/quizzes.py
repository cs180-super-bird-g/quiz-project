"""Quiz routes using the same provider and JSON format as the shared models."""
import json

from flask import Blueprint, jsonify, request

from .auth import current_user
from .common import APIError, read_body, transaction
from .validation import QUIZ_FIELDS, validate_quiz
from data_common import VisibilityEnum
from data_quiz import Quiz

quizzes = Blueprint('quizzes', __name__, url_prefix='/api')


def quiz_response(quiz, summary=False):
    result = json.loads(quiz.to_json())
    if summary:
        result.pop('questions')
    return result


def find_quiz(quiz_id, user=None, owner_required=False):
    quiz = Quiz.from_id(quiz_id)
    if quiz is None:
        raise APIError('Quiz not found', 404)
    owns_quiz = user is not None and quiz.owner_id == user.user_id
    if quiz.visibility == VisibilityEnum.PRIVATE and not owns_quiz:
        raise APIError('Quiz not found', 404)
    if owner_required and not owns_quiz:
        raise APIError('Only the owner can change this quiz', 403)
    return quiz


def apply_quiz_changes(quiz, body):
    for field in ('title', 'description', 'visibility'):
        if field in body:
            setattr(quiz, field, body[field])
    if 'questions' in body:
        quiz.load_quizdata({'questions': body['questions']})
    quiz.update_record()


@quizzes.get('/quizzes')
def list_quizzes():
    query = request.args.get('q', '').strip()
    if len(query) > 200:
        raise APIError('Search must be at most 200 characters')
    items = Quiz.search_public(query) if query else Quiz.list_public()
    return jsonify([quiz_response(quiz, summary=True) for quiz in items])


@quizzes.get('/quizzes/mine')
def list_owned_quizzes():
    user = current_user()
    return jsonify([quiz_response(quiz, summary=True)
                    for quiz in Quiz.list_by_owner(user.user_id)])


@quizzes.get('/quizzes/<int:quiz_id>')
def get_quiz(quiz_id):
    return jsonify(quiz_response(find_quiz(quiz_id, current_user(required=False))))


def quiz_counters(quiz):
    return {
        'quiz_id': quiz.quiz_id,
        'views': quiz.views,
        'practice_plays': quiz.practice_plays,
    }


@quizzes.post('/quizzes/<int:quiz_id>/views')
@transaction
def record_quiz_view(quiz_id):
    """Record a page view through the atomic increment query."""
    quiz = find_quiz(quiz_id, current_user(required=False))
    quiz.add_view()
    return jsonify(quiz_counters(quiz))


@quizzes.post('/quizzes/<int:quiz_id>/practice-plays')
@transaction
def record_practice_play(quiz_id):
    """Record starting practice; answers and scores remain client-side."""
    quiz = find_quiz(quiz_id, current_user(required=False))
    quiz.add_practice_play()
    return jsonify(quiz_counters(quiz))


@quizzes.post('/quizzes')
@transaction
def create_quiz():
    user = current_user()
    body = read_body(QUIZ_FIELDS)
    validate_quiz(body, creating=True)
    quiz = Quiz.new_quiz(body['title'], user.user_id)
    apply_quiz_changes(quiz, body)
    return jsonify(quiz_response(quiz)), 201


@quizzes.patch('/quizzes/<int:quiz_id>')
@transaction
def edit_quiz(quiz_id):
    quiz = find_quiz(quiz_id, current_user(), owner_required=True)
    body = read_body(QUIZ_FIELDS)
    validate_quiz(body)
    apply_quiz_changes(quiz, body)
    return jsonify(quiz_response(quiz))


@quizzes.delete('/quizzes/<int:quiz_id>')
@transaction
def remove_quiz(quiz_id):
    quiz = find_quiz(quiz_id, current_user(), owner_required=True)
    quiz.delete()
    return '', 204
