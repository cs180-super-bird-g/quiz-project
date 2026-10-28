"""Resolve Ruben's provider per Flask context instead of sharing a connection."""
from pathlib import Path

from flask import current_app, g
from werkzeug.local import LocalProxy

from database_providers.sqlite import SqliteProvider


def get_provider():
    if 'database_provider' not in g:
        if current_app.config.get('DATABASE_PROVIDER', 'sqlite') != 'sqlite':
            raise ValueError('Unsupported database provider')
        path = current_app.config.get(
            'DATABASE', str(Path(current_app.root_path) / 'db' / 'db.sqlite')
        )
        g.database_provider = SqliteProvider(path)
    return g.database_provider


# Existing User and Quiz methods can continue using db.provider.
provider = LocalProxy(get_provider)
connect_database = get_provider


def close_database(error=None):
    instance = g.pop('database_provider', None)
    if instance is not None:
        instance.close()
