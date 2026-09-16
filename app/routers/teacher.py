from fastapi import APIRouter, HTTPException, Depends
from app.database import Session
from app.models import Teacher, SubjectClass, Users
from app.schemas import TeacherResponse, CreateTeacherRequest
from app.auth.jwt_handler import get_current_admin
from passlib.context import CryptContext

router = APIRouter()

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

@router.get("/teachers", response_model=list[TeacherResponse])
async def get_teachers(
    current_admin = Depends(get_current_admin)
):
    db = Session()

    try:
        teachers = db.query(Teacher).all()
        responses = []

        for teacher in teachers:

            responses.append({
                "id": teacher.id,
                "full_name": teacher.full_name,
                "username": teacher.username,
                "assignments": [
                    {
                        "class_name": assignment.classroom.class_name,
                        "subject": assignment.subject.subject_name
                    }
                    for assignment in teacher.assignments
                ]
            })

        return responses

    finally:
        db.close()

@router.post("/teachers")
async def create_teacher(
    data: CreateTeacherRequest,
    current_admin = Depends(get_current_admin)
):

    db = Session()
    try:
        teach = (
            db.query(Teacher)
            .filter(Teacher.username == data.username)
            .first()
        )
        if teach:
            return {
                "message":"teacher exists"
            }

        new_teacher = Teacher(
            full_name=data.full_name,
            username=data.username,
            hashed_pass=pwd_context.hash(data.password),
            role = data.role
        )

        db.add(new_teacher)
        db.commit()

        db.refresh(new_teacher)

        new_teacher_user = Users(
            role = "TEACHER",
            teacher_id = new_teacher.id
        )

        db.add(new_teacher_user)
        db.commit()

        for assignment in data.assignments:
            subject_class = (
                db.query(SubjectClass)
                .filter(
                    SubjectClass.class_id==assignment.class_id,
                    SubjectClass.subject_id==assignment.subject_id
                )
                .first()
            )
            if not subject_class:
                continue
            subject_class.teacher_id = new_teacher.id
        db.commit()

        return {
            "message":"teacher created successfully"
        }
    finally:
        db.close()

@router.delete("/teachers/{teacher_id}")
async def delete_teacher(
    teacher_id: int,
    current_admin = Depends(get_current_admin)
):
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

        for assignment in teach.assignments:
            assignment.teacher_id = None

        teacher_user = (
            db.query(Users)
            .filter(Users.teacher_id == teach.id)
            .first()
        )

        db.delete(teacher_user)
        db.delete(teach)
        db.commit()
        return {
            "message":"teacher deleted successfully"
        }
    finally:
        db.close()