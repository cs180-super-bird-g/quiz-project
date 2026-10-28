"""Validation rules for account names and editable quiz content."""
import re

from .common import APIError

QUIZ_FIELDS = {'title', 'description', 'visibility', 'questions'}


def validate_name(name):

    if not isinstance(name, str):
        raise APIError('Name must be a string')

    name = name.strip()

    if not re.fullmatch(r'[A-Za-z0-9_]{3,30}', name):
        raise APIError('Name must be 3-30 letters, digits, or underscores')

    return name


def validate_email(email):
    if not isinstance(email, str):
        raise APIError('Email must be a string')
    email = email.strip().lower()
    if len(email) > 254 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email):
        raise APIError('Enter a valid email address')
    return email


def validate_quiz(body, creating=False):
    """Validate editable quiz fields without changing any stored data."""

    if not isinstance(body, dict) or not body or set(body) - QUIZ_FIELDS:
        raise APIError('Provide editable quiz fields only')

    if creating and 'title' not in body:
        raise APIError('Title is required')

    if 'title' in body and (
        not isinstance(body['title'], str) or not body['title'].strip()
    ):
        raise APIError('Title must be a non-empty string')

    if 'description' in body and not isinstance(body['description'], str):
        raise APIError('Description must be a string')

    if 'visibility' in body and (
        type(body['visibility']) is not int or body['visibility'] not in (0, 1, 2)
    ):
        raise APIError('Visibility must be 0, 1, or 2')

    if 'questions' in body:
        if not isinstance(body['questions'], list):
            raise APIError('Questions must be an array')
        for question in body['questions']:
            validate_question(question)
    return body



def validate_question(question):
    if not isinstance(question, dict):
        raise APIError('Each question must be an object')

    kind = question.get('keyword')

    if kind not in ('choice', 'response'):
        raise APIError('Question type must be choice or response')

    if not isinstance(question.get('text'), str) or not question['text'].strip():
        raise APIError('Question text must be a non-empty string')

    answer_field = 'options' if kind == 'choice' else 'answers'

    if set(question) - {'keyword', 'text', 'time', 'value', answer_field}:
        raise APIError('Unknown question field')

    answers = question.get(answer_field)

    if not isinstance(answers, list) or not answers:
        raise APIError('Question must have at least one choice or answer')

    for answer in answers:

        if kind == 'choice':

            if (
                not isinstance(answer, dict)
                or set(answer) != {'text', 'is_correct'}
                or not isinstance(answer['text'], str)
                or type(answer['is_correct']) is not bool
            ):
                raise APIError('Each choice needs text and a boolean is_correct')

        else:

            if not isinstance(answer, str):
                raise APIError('Answers must be regex strings')

            try:
                re.compile(answer)

            except re.error:
                raise APIError('Invalid answer regex') from None


    for field in ('time', 'value'):

        if field in question and (
            type(question[field]) is not int or question[field] <= 0
        ):
            raise APIError('Question time and value must be positive integers')
