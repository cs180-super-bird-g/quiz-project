# Common/shared class/type data 
from enum import IntEnum

class AuthorityEnum(IntEnum):
    GUEST   = 0
    USER    = 1
    ADMIN   = 2
class VisibilityEnum(IntEnum):
    PRIVATE  = 0
    UNLISTED = 1
    PUBLIC   = 2
