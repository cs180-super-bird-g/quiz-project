import sys
import json
import random
sys.path.append("../") 
from init import *
from data_common import *
from database_provider import DatabaseProvider

import sqlite3

DB_PATH = "db/db.sqlite"

class SqliteProvider(DatabaseProvider):
    connection : sqlite3.Connection
    def __init__(self):
        super().__init__()
        self.connection = sqlite3.connect(DB_PATH)
        self.connection.row_factory = sqlite3.Row
        self.connection.autocommit = True
        print(f"SQLITE db connected")
    def __del__(self):
        self.connection.close()
    @staticmethod
    def row_to_dict(row : sqlite3.Row) -> dict:
        """Converts the sqlite3.Row to a plain dictionary where each column name is a key"""
        d = {}
        for key in row.keys():
            d[key] = row[key]
        return d
    def get_user_data(self, user_id : int) -> dict:
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM Users WHERE UserId = ?",(user_id,))
        r = cursor.fetchone()
        if (r is None):
            raise ValueError

        d = self.row_to_dict(r)
        # update the types of certain values
        d['Authority'] = AuthorityEnum(d['Authority'])
        d['Settings'] = json.loads(d['Settings'])

        cursor.close()
        return d
    def get_quiz_data(self, quiz_id : int) -> dict:
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM Quizes WHERE QuizId = ?",(quiz_id,))
        r = cursor.fetchone()
        if (r is None):
            raise ValueError

        d = self.row_to_dict(r)
        # update the types of certain values
        d['Visibility'] = VisibilityEnum(d['Visibility'])
        d['QuizData'] = json.loads(d['QuizData'])

        cursor.close()
        return d
    def update_user_data(self, user_id : int, values : dict):
        query = """
        UPDATE Users
        SET
            Name = :Name,
            Settings = :Settings,
            Authority = :Authority
        WHERE UserId = :UserId
        """
        values['UserId'] = user_id

        cursor = self.connection.cursor()
        cursor.execute(query,values)

        cursor.close()
    def update_quiz_data(self, quiz_id : int, values : dict):
        query = """
        UPDATE Quizes 
        SET
            Title = :Title, 
            Description = :Description,
            OwnerId = :OwnerId,
            TimeUpdated = :TimeUpdated,
            Visibility = :Visibility,
            QuizData = :QuizData
        WHERE QuizId = :QuizId;
        """
        values['QuizId'] = quiz_id

        cursor = self.connection.cursor()
        cursor.execute(query,values)

        cursor.close()
    def new_user_data(self, data : dict) -> int:
        cursor = self.connection.cursor()
        user_id : int = 0
        # Get random unused ID
        while True:
            user_id = random.randint(1,0xffff)
            cursor.execute("SELECT * FROM Users WHERE UserId = ?",(user_id,))
            r = cursor.fetchone()
            if (r is None):
                break
        data['UserId'] = user_id
        query = """
        INSERT INTO Users(UserId, Name, PasswordHash, TimeCreated, Settings, Authority)
        VALUES (:UserId, :Name, :PasswordHash, :TimeCreated, :Settings, :Authority);
        """
        cursor.execute(query,data)

        cursor.close()

        return user_id
    def new_quiz_data(self, data : dict) -> int:
        cursor = self.connection.cursor()
        quiz_id : int = 0
        # Get random unused ID
        while True:
            quiz_id = random.randint(1,0xffff)
            cursor.execute("SELECT * FROM Quizes WHERE QuizId = ?",(quiz_id,))
            r = cursor.fetchone()
            if (r is None):
                break
        data['QuizId'] = quiz_id
        query = """
        INSERT INTO Quizes(QuizId, Title, Description, OwnerId, TimeCreated, TimeUpdated,
            Visibility, Views, PracticePlays, QuizData)
        VALUES (:QuizId, :Title, :Description, :OwnerId, :TimeCreated, :TimeUpdated,
            :Visibility, :Views, :PracticePlays, :QuizData);
        """
        cursor.execute(query,data)

        cursor.close()

        return quiz_id
    def increment_quiz_views(self, quiz_id : int):
        cursor = self.connection.cursor()

        query = """
        UPDATE Quizes
        SET
            Views = Views + 1
        WHERE QuizId = ?
        """

        cursor.execute(query,(quiz_id,))

        if (cursor.rowcount < 1):
            raise ValueError

        cursor.close()
    def increment_quiz_practice_plays(self, quiz_id : int):
        cursor = self.connection.cursor()

        query = """
        UPDATE Quizes
        SET
            PracticePlays = PracticePlays + 1
        WHERE QuizId = ?
        """

        cursor.execute(query,(quiz_id,))

        if (cursor.rowcount < 1):
            raise ValueError

        cursor.close()
