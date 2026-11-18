"""Run the local account reference UI with its own persistent demo database."""
from argparse import ArgumentParser
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'QuizSite'))

from main import app
from database_functions import get_provider


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=5011)
    parser.add_argument('--database', default=str(ROOT / 'QuizSite/db/auth-demo.sqlite'))
    args = parser.parse_args()
    app.config['DATABASE'] = args.database

    # Seed through the real API only when this demo database has no users.
    # Restarting the server never resets a teammate's edited credentials.
    with app.app_context():
        empty = get_provider().connection.execute('SELECT COUNT(*) FROM Users').fetchone()[0] == 0
    if empty:
        response = app.test_client().post('/api/auth/register', json={
            'name': 'demo_user',
            'email': 'demo@example.com',
            'password': 'demo-password-123',
        })
        if response.status_code != 201:
            raise RuntimeError(response.get_json())
        print('Created demo account: demo@example.com / demo-password-123', flush=True)
    else:
        print('Using existing demo accounts; credentials were not reset.', flush=True)

    print(f'Open http://127.0.0.1:{args.port}/api-demo', flush=True)
    app.run(host='127.0.0.1', port=args.port, debug=False)


if __name__ == '__main__':
    main()
