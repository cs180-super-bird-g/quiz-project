# run "pip install bcrypt" in terminal
import bcrypt #library for hashing

def hashPass(plainTextPass: str) -> str:
    #convert pass to bytes
    passByte = plainTextPass.encode('utf-8') #utf-8 becomes bytes, necessary for bcrypt
    #generate secure salt (random string added to password before hash)
    #bycrypt
    salt = bcrypt.gensalt()
    hashByte = bcrypt.hashpw(passByte, salt)

    return hashed_bytes.decode('utf-8')

def verifyPass(plainTextPass: str, storeHashStr: str) -> bool:
    passByte = plainTextPass.encode('utf-8')
    storedHashByte = storedHashByte.encode('utf-8')
    return bcrypt.checkpw(passByte, storedHashByte)
