from fastapi import APIRouter, Depends
from app.database import Session, DBSession, get_db
from app.models import Admin, Teacher, Student, Parent, CanteenAdmin
from app.schemas import LoginRequest
from passlib.context import CryptContext
from app.auth.jwt_handler import create_access_token
 
router = APIRouter()

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

@router.post("/login")
async def login(data: LoginRequest, db: DBSession = Depends(get_db)):

    if data.role == "admin":

        # ordinary admin first; only fall through to canteen admin if no Admin row matches
        admin = db.query(Admin).filter(Admin.name == data.username).first()
        if admin:
            passcheck = pwd_context.verify(
                data.password,
                admin.hashed_pass
            )
            if not passcheck:
                return {
                    "message":"Invalid username or password"
                }
            token = create_access_token(
                {
                    "id":admin.id,
                    "role":"admin"
                }
            )
            return {
                "access_token": token,
                "token_type": "bearer",
                "role": "admin"
            }

        canteen_admin = (
            db.query(CanteenAdmin)
            .filter(CanteenAdmin.username == data.username)
            .first()
        )
        if not canteen_admin:
            return {
                "message":"Invalid username or password"
            }
        passcheck = pwd_context.verify(
            data.password,
            canteen_admin.hashed_pass
        )
        if not passcheck:
            return {
                "message":"Invalid username or password"
            }
        token = create_access_token(
            {
                "id":canteen_admin.id,
                "role":"canteen_admin"
            }
        )
        return {
            "access_token": token,
            "token_type": "bearer",
            "role": "canteen_admin"
        }
    elif data.role == "teacher":
        
        teacher = db.query(Teacher).filter(Teacher.username==data.username).first()
        if not teacher:
            return {
                "message":"Invalid username or password"
            }
        passcheck = pwd_context.verify(
            data.password,
            teacher.hashed_pass
        )
        if not passcheck:
            return {
                "message":"Invalid username or password"
            }
        token = create_access_token(
            {
                "id":teacher.id,
                "role":"teacher"
            }
        )
        return {
            "access_token":token,
            "token_type":"bearer",
            "role":"teacher",
        }
    elif data.role == "student":
        
        student = db.query(Student).filter(Student.username==data.username).first()
        if not student:
            return {
                "message":"Invalid username or password"
            }
        passchk = pwd_context.verify(
            data.password,
            student.hashed_pass
        )
        if not passchk:
            return {
                "message":"Invalid username or password"
            }
        token = create_access_token(
            {
                "id":student.id,
                "role":"student"
            }
        )
        return {
            "access_token":token,
            "token_type":"bearer",
            "role":"student"
        }
    elif data.role == "parent":

        parent = (
            db.query(Parent)
            .filter(Parent.username == data.username)
           .first()
        )

        if not parent:
            return {
                "message":"Invalid username or password"
            }

        passcheck = pwd_context.verify(
            data.password,
            parent.hashed_pass
        )
        if not passcheck:
            return {
                "message":"Invalid username or password"
            }

        token = create_access_token(
            {
                "id":parent.id,
                "role":"parent"
            }
        )
        return {
            "access_token":token,
            "token_type":"bearer",
            "role":"parent"
        }

    else:
        return {
            "message":f"{data.role}s dont exist yet"
        }
