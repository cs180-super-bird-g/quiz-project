import sys
sys.path.append("../") 
from init import *
from database_provider import DatabaseProvider

class SqliteProvider(DatabaseProvider):
    def __init__(self):
        super().__init__()
        print("hello")

