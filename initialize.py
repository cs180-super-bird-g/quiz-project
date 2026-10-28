# This is a script that will be used to initialize an instance of the service's
# initial status (set up initial entries in the database, etc.)
import sqlite3
import os
import pathlib
from argparse import ArgumentParser

DB_PATH = "QuizSite/db/db.sqlite"
USER_DEF_PATH = "sql-def/users.sql"
QUIZ_DEF_PATH = "sql-def/quizes.sql"

argparser = ArgumentParser()
argparser.add_argument("--sql",
    help="additional files to execute as SQL commands to generate initial data / etc", 
    required=False,default=[],
    dest="sql",
    nargs='*',
)

if __name__ == "__main__":
    args = argparser.parse_args()
    # Load def files
    user_def : str = '_'
    quiz_def : str = '_'
    f = None
    try:
        f = open(USER_DEF_PATH,'r',encoding='utf-8')
        user_def = f.read()
    except:
        print(f"error reading user DB def at {USER_DEF_PATH}")
    finally:
        if not (f is None):
            f.close()
    try:
        f = open(QUIZ_DEF_PATH,'r',encoding='utf-8')
        quiz_def = f.read()
    except:
        print(f"error reading quiz DB def at {QUIZ_DEF_PATH}")
    finally:
        if not (f is None):
            f.close()
    if (user_def == '_') or (quiz_def == '_'):
        exit()
    # Create database
    if os.path.isfile(DB_PATH):
        confirmation = input("db file already exists!\nOverwrite? (y / n)\n> ")
        if confirmation.startswith('y') == False:
            exit()
        os.remove(DB_PATH)
    if not (os.path.isdir(os.path.split(DB_PATH)[0])):
        os.makedirs(os.path.split(DB_PATH)[0])
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # execute initial tables
    cursor.executescript(user_def)
    cursor.executescript(quiz_def)

    # execute initial commands given
    for sql in args.sql:
        sql_text : str = '_'
        try:
            f = open(sql,'r',encoding='utf-8')
            sql_text = f.read()
        except:
            print(f"error reading given SQL command file at {sql}")
        finally:
            if not (f is None):
                f.close()
        if sql_text == '_':
            continue
        cursor.executescript(sql_text)
    
    connection.commit()
    connection.close()
