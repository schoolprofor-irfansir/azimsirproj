from fastapi import APIRouter, Depends, HTTPException, Response
from app.schemas import StudentResponse, CreateStudentRequest, UpdateStudentRequest
from typing import List
from io import BytesIO
import qrcode
from app.database import Session
from app.auth.jwt_handler import get_current_admin, get_current_admin_or_canteen_admin
from app.models import Student, Parent, ParentStudent, Users
from passlib.context import CryptContext

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

router = APIRouter()

@router.get(
    "/classes/{class_id}/students",
    response_model=List[StudentResponse]
)
async def show_students(
    class_id:int, 
    current_admin=Depends(get_current_admin)
):
    db = Session()
    try:
        students = (
            db.query(Student)
            .filter(Student.class_id==class_id)
        )
        return students
    finally:
        db.close()

@router.post("/classes/{class_id}/students")
async def create_student(
    class_id: int,
    data: CreateStudentRequest,
    current_admin = Depends(get_current_admin)
):
    db = Session()

    try:
        student = (
            db.query(Student)
            .filter(Student.roll_no==data.roll_no)
            .filter(Student.class_id == class_id)
            .first()
        )

        if student:
            return {
                "message":"student already exist"
            }

        hashpass = pwd_context.hash(data.password)
        
        new_student = Student(
            full_name=data.full_name,
            roll_no=data.roll_no,
            hashed_pass=hashpass,
            username=data.username,
            class_id=class_id
        )



        db.add(new_student)
        db.commit()
        db.flush()

        new_user = Users(
            role = "STUDENT",
            student_id = new_student.id
        )

        db.add(new_user)

        paren = (
            db.query(Parent)
            .filter(Parent.username==data.parent_username)
            .first()
        )

        if paren:
            link = ParentStudent(
                student_id=new_student.id,
                parent_id=paren.id,
            )
            db.add(link)
            db.flush()

        else:

            hashed = pwd_context.hash(data.parent_password)

            new_parent = Parent(
                full_name=data.parent_name,
                username=data.parent_username,
                hashed_pass=hashed
            )

            db.add(new_parent)
            db.flush()

            new_parent_link = ParentStudent(
                student_id=new_student.id,
                parent_id=new_parent.id
            )

            db.add(new_parent_link)
            db.commit()

            new_parent_user = Users(
                role="PARENT",
                parent_id=new_parent.id
            )

            db.add(new_parent_user)
            
        db.commit()
        
        return {
            "message":"student created succesfully",
            "student_id": new_student.id
        }
    finally:
        db.close()


@router.get("/students/{student_id}/qr")
def student_qr(
    student_id: int,
    download: bool = False,
    current_user = Depends(get_current_admin_or_canteen_admin)
):
    db = Session()

    try:
        student = (
            db.query(Student)
            .filter(Student.id == student_id)
            .first()
        )

        if not student:
            raise HTTPException(
                status_code=404,
                detail="student not found"
            )

        # permanent identity: rendered from the stored token, never regenerated
        qr_token = student.qr_token

    finally:
        db.close()

    image = qrcode.make(qr_token)

    buffer = BytesIO()
    image.save(buffer, format="PNG")

    headers = {
        "Cache-Control": "private, max-age=300"
    }

    if download:
        headers["Content-Disposition"] = (
            f'attachment; filename="brightloop-student-{student_id}-qr.png"'
        )

    return Response(
        content=buffer.getvalue(),
        media_type="image/png",
        headers=headers
    )

@router.delete("/students/{student_id}")
async def delete_student(
    student_id: int, 
    current_admin = Depends(get_current_admin)
):
    db = Session()

    try:
        student = (
            db.query(Student)
            .filter(Student.id == student_id)
            .first()
        )

        if not student:
            return {
                "message":"student dont exist"
            }

        user = (
            db.query(Users)
            .filter(Users.student_id==student_id)
            .first()
        )

        db.delete(user)

        parent_student_relo = (
            db.query(ParentStudent)
            .filter(
                ParentStudent.student_id == student_id
            )
            .first()
        )

        parent_id = parent_student_relo.parent_id

        db.delete(parent_student_relo)
        db.commit()

        check_parent = (
            db.query(ParentStudent)
            .filter(ParentStudent.parent_id==parent_id)
            .all()
        )

        if not check_parent:
            parent = (
                db.query(Parent)
                .filter(Parent.id==parent_id)
                .first()
            )

            db.delete(db.query(Users).filter(Users.parent_id==parent_id).first())
            db.delete(parent)
            db.commit()

        db.delete(student)
        db.commit()
    finally:
        db.close()

@router.put("/students/{student_id}")
async def update_student(
    student_id: int, data: UpdateStudentRequest, 
    current_admin = Depends(get_current_admin)
):
    db = Session()

    try:
        student = (
            db.query(Student)
            .filter(Student.id == student_id)
            .first()
        )

        if not student:
            return {
                "message":"student doesnt exist"
            }

        student.full_name = data.full_name
        student.roll_no = data.roll_no
        student.username = data.username

        db.commit()
        db.refresh(student)

        return {
            "message":"student updated"
        }

    finally:
        db.close()
        