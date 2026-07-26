from .models import Admin
from .database import Session
from passlib.context import CryptContext

db = Session()

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

name = input("enter a name ")
passwd = input("enter password ")

hashed = pwd_context.hash(passwd)

adm = Admin(
    name=name,
    hashed_pass=hashed
)

db.add(adm)
db.commit()
db.close()