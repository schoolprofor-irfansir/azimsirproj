from fastapi import APIRouter
from app.database import Session
from app.models import Admin, Teacher
from app.schemas import LoginRequest
from passlib.context import CryptContext

router = APIRouter()

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

@router.post("/login")
async def login(data: LoginRequest):
    db = Session()
    if data.role == "admin":
        try:
            admin = db.query(Admin).filter(Admin.name == data.username).first()
            if not admin:
                return {
                    "message":"admin doesnt exist"
                }
            passcheck = pwd_context.verify(
                data.password,
                admin.hashed_pass
            )
            if not passcheck:
                return {
                    "message":"wrong pass"
                }
            return {
                "message":"login success",
                "role":"admin"
            }
        finally:
            db.close()
    elif data.role == "teacher":
        try:
            teacher = db.query(Teacher).filter(Teacher.username==data.username).first()
            if not teacher:
                return {
                    "message":"teacher doesnt exist"
                }
            passcheck = pwd_context.verify(
                data.password,
                teacher.hashed_pass
            )
            if not passcheck:
                return {
                    "message":"wrong pass"
                }
            return {
                "message":"login success",
                "role":"teacher",
                "teacher_id": teacher.id
            }
        finally:
            db.close()
    else:
        return {
            "message":f"{data.role}s dont exist yet"
        }