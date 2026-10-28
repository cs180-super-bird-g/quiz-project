"""Initialize the shared SQLite database without deleting existing data."""
from argparse import ArgumentParser
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / 'QuizSite'))
from database_providers.sqlite import SqliteProvider


def main():
    parser = ArgumentParser()
    parser.add_argument('--database', default=str(Path(__file__).parent / 'QuizSite/db/db.sqlite'))
    parser.add_argument('--sql', nargs='*', default=[], help='Optional trusted SQL seed files')
    args = parser.parse_args()
    provider = SqliteProvider(args.database)
    try:
        for filename in args.sql:
            provider.connection.executescript(Path(filename).read_text())
        provider.connection.commit()
    finally:
        provider.close()
    print(f'Database initialized: {args.database}')


if __name__ == '__main__':
    main()
