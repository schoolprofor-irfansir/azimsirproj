from fastapi import APIRouter, HTTPException
from app.database import Session
from app.models import Teacher, TeacherClass
from app.schemas import TeacherResponse, CreateTeacherRequest
from passlib.context import CryptContext

router = APIRouter()

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

@router.get("/teachers", response_model=list[TeacherResponse])
async def get_teachers():
    db = Session()
    try:
        teachers = db.query(Teacher).all()
        responses = []

        for teacher in teachers:
            responses.append({
                "id":teacher.id,
                "full_name":teacher.full_name,
                "username":teacher.username,
                "classes":[
                    assignment.classroom.class_name
                    for assignment in teacher.classes
                ],
                "subjects":[
                    assignment.subject
                    for assignment in teacher.classes
                ]
                
            })
        return responses
    finally:
        db.close()

@router.post("/teachers")
async def create_teacher(data: CreateTeacherRequest):

    db = Session()
    try:
        existing = (
            db.query(Teacher)
            .filter(Teacher.username==data.username)
            .first()
        )

        if existing:
            raise HTTPException(
                status_code=400,
                detail="username already exists"
            )

        hashed_pwd = pwd_context.hash(data.password)

        teacher = Teacher(
            full_name=data.full_name,
            username=data.username,
            hashed_pass=hashed_pwd,
        )

        db.add(teacher)
        db.commit()
        db.refresh(teacher)

        for class_id in data.classes:

            assignment = TeacherClass(
                teacher_id=teacher.id,
                class_id=class_id,
                subject="General"
            )

            db.add(assignment)

        db.commit()

        return {
            "message":"teacher created successfully"
        }
    finally:
        db.close()

@router.delete("/teachers/{teacher_id}")
async def delete_teacher(teacher_id: int):
    db = Session()

    try:
        teach = (
            db.query(Teacher)
            .filter(Teacher.id == teacher_id)
            .first()
        )
        if not teach:
            raise HTTPException(
                status_code=400,
                detail="teacher doesnt exist"
            )
        db.delete(teach)
        db.commit()
    finally:
        db.close()