import sys
sys.path.append("../") 
from database import *
import database_functions as db
from time import time

def get_test_data_user() -> User:
    user = User()

    user.user_id = 1
    user.name = "Tester"
    user.time_created = int(time())
    user.settings = {}
    user.authority = AuthorityEnum.USER

    return user

original_get_user_data = db.provider.get_user_data
def mock_get_user_data(user_id: int) -> dict:
    if user_id == 1:
        test_user = get_test_data_user()
        return {
            "UserId": test_user.user_id,
            "Name": test_user.name,
            "TimeCreated": test_user.time_created,
            "Settings": test_user.settings, 
            "Authority": int(test_user.authority)
        }
    return original_get_user_data(user_id)

db.provider.get_user_data = mock_get_user_data