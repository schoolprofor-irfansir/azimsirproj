from .models import Admin, Users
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

user = Users(
    role="ADMIN"
)


db.add(adm)
db.add(user)
db.commit()
db.close()