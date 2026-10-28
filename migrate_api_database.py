"""Copy an old API database into the shared schema; leave the source untouched."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / 'QuizSite'))
from database_providers.sqlite import SqliteProvider


def migrate(source, destination):
    source = Path(source).resolve()
    destination = Path(destination).resolve()
    if not source.is_file():
        raise ValueError('Source database does not exist')
    if destination.exists():
        raise ValueError('Destination already exists; choose a new file')

    old = sqlite3.connect(source.as_uri() + '?mode=ro', uri=True)
    old.row_factory = sqlite3.Row
    new = None
    try:
        new = SqliteProvider(destination)
        with new.transaction():
            for user in old.execute('SELECT * FROM users'):
                new.connection.execute(
                    '''INSERT INTO Users (UserId, Name, PasswordHash, Token, TimeCreated,
                       Settings, Authority) VALUES (?, ?, ?, ?, ?, ?, ?)''',
                    tuple(user[key] for key in
                          ('id', 'name', 'auth', 'token', 'time_created', 'settings', 'authority')),
                )
            for quiz in old.execute('SELECT * FROM quizzes'):
                data = json.loads(quiz['quiz_data'])
                for question in data['questions']:
                    question['keyword'] = question.pop('type')
                    if 'choices' in question:
                        question['options'] = question.pop('choices')
                new.connection.execute(
                    '''INSERT INTO Quizes (QuizId, Title, Description, OwnerId, TimeCreated,
                       TimeUpdated, Visibility, Views, PracticePlays, QuizData)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                    tuple(quiz[key] for key in ('id', 'title', 'description', 'owner_id',
                          'time_created', 'time_updated', 'visibility', 'views', 'practice_plays'))
                    + (json.dumps(data),),
                )
            for tag in old.execute('SELECT * FROM tag_map'):
                new.connection.execute('INSERT INTO tag_map VALUES (?, ?)', tuple(tag))
    finally:
        old.close()
        if new is not None:
            new.close()


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('destination')
    args = parser.parse_args()
    migrate(args.source, args.destination)
    print(f'Migrated to {args.destination}; source preserved')
