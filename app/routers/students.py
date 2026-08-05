from fastapi import APIRouter
from app.schemas import StudentResponse, CreateStudentRequest, UpdateStudentRequest
from typing import List
from app.database import Session
from app.models import Student, Parent, ParentStudent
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
async def show_students(class_id:int):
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
    data: CreateStudentRequest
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
        db.flush()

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

        return {
            "message":"student created succesfully"
        }
    finally:
        db.close()

@router.delete("/students/{student_id}")
async def delete_student(student_id: int):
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

        db.delete(student)
        db.commit()
    finally:
        db.close()

@router.put("/students/{student_id}")
async def update_student(student_id: int, data: UpdateStudentRequest):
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
        