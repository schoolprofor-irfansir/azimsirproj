from fastapi import APIRouter
from app.database import Session
from app.models import Admin, Teacher, Student
from app.schemas import LoginRequest
from passlib.context import CryptContext
from app.auth.jwt_handler import create_access_token
 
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
        finally:
            db.close()
    elif data.role == "student":
        try:
            student = db.query(Student).filter(Student.username==data.username).first()
            if not student:
                return {
                    "message":"invalid username"
                }
            passchk = pwd_context.verify(
                data.password,
                student.hashed_pass
            )
            if not passchk:
                return {
                    "message":"wrong pass"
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
        finally:
            db.close()
    else:
        return {
            "message":f"{data.role}s dont exist yet"
        }

