"""SQLite connection lifecycle and schema initialization.

Model imports are kept for compatibility with the original database module.
"""
import sqlite3
from pathlib import Path
from flask import g

from data_common import AuthorityEnum, VisibilityEnum
from data_question import ChoiceOption, ChoiceQuestion, Question, ResponseQuestion
from data_quiz import Quiz
from data_user import User
from init import app

SCHEMA_PATH = Path(__file__).with_name('schema.sql')


def get_db():
    """One SQLite connection per request; the default file is local to the app."""
    if 'db' not in g:
        path = app.config.get('DATABASE', str(Path(app.root_path) / 'quiz.sqlite'))
        connection = sqlite3.connect(path)
        connection.row_factory = sqlite3.Row
        connection.execute('PRAGMA foreign_keys = ON')
        connection.executescript(SCHEMA_PATH.read_text(encoding='utf-8'))
        g.db = connection
    return g.db


@app.teardown_appcontext
def close_db(error=None):
    connection = g.pop('db', None)
    if connection is not None:
        connection.close()
