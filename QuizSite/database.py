"""Shared database access for API routes and Ruben's model classes."""
from data_common import AuthorityEnum, VisibilityEnum
from data_question import ChoiceOption, ChoiceQuestion, Question, ResponseQuestion
from data_quiz import Quiz
from data_user import User
from database_functions import close_database, get_provider
from init import app


def get_db():
    """Expose the shared connection for initialization and database assertions."""
    return get_provider().connection


app.teardown_appcontext(close_database)
