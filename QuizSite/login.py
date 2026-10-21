#pyodbc connects python to database & bcrypt is hash library
import pyodbc
import bcrypt
import password

#SERVER CONNECTION GOES HERE (also connect to users.sql)

def registerUser(username, plainPass):
    #utf-8 necessary bc bcrypt only works on bytes
    hashStr = password.hashPass(username, plainPass)

    #trycatch logic assisted by chatgpt
    try:
        sql = "INSERT INTO Users (Username, PasswordHash) VALUES (?, ?)"
        parameters = (username, hashStr)

        cursor.execute(sql, params)
        conn.commit()
        print(f"user ' {username}' registered success")
    except pyodbc.IntegrityError:
        print("username already exists")


def loginUser(username, plainPass):
    #sql logic, lookup username
    cursor.execute("SELECT PasswordHash FROM Users WHERE Username = ?", (username))
    row = cursor.fetchone()

    if row is None: #validate username
        print("invalid username/password")
        return False;

    storeHash = row[0]#extract hash & compare
    if password.verifyPass(username, storeHash):
        print("login success")
        return True
    else:
        print("invalid username/pass")
        return False