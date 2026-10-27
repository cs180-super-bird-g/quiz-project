from init import *
from database_providers.sqlite import SqliteProvider
from database_provider import DatabaseProvider
# could be fully dynamic but that is messy in python

provider : DatabaseProvider

def connect_database():
    global provider
    """Initializes database connection using the configured provider"""
    match config['DATABASE_PROVIDER']:
        case 'sqlite':
            provider = SqliteProvider()
        case _:
            pass # invalid

connect_database()
