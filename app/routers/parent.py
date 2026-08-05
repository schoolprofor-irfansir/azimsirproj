from fastapi import APIRouter, Depends, HTTPException
from app.database import DBSession, get_db
from app.models import Parent, Student, ParentStudent
from app.auth.jwt_handler import get_current_parent, get_current_student
from app.schemas import ParentDashboardResp, ParentChildResp

router = APIRouter()

@router.get("/parent/dashboard", response_model=ParentDashboardResp)
async def get_parent(
    current_parent: Parent = Depends(get_current_parent),
    db: DBSession = Depends(get_db)
):
    return {
        "parent_name": current_parent.full_name
    }

@router.get("/parent/children", response_model=ParentChildResp)
async def child_select(
    current_parent: Parent = Depends(get_current_parent)
):
    
    return {
        "parent_name": current_parent.full_name,

        "children":[
            {
                "student_id": link.student.id,
                "full_name": link.student.full_name,
                "roll_no": link.student.roll_no
            }
            for link in current_parent.children
        ]
    }

@router.get("/parent/subjects/{student_id}")
async def student_page(
    student_id: int,
    current_parent: Student = Depends(get_current_parent),
    db: DBSession = Depends(get_db)
):
    link = (
        db.query(ParentStudent)
        .filter(
            ParentStudent.parent_id == current_parent.id,
            ParentStudent.student_id == student_id
        )
        .first()
    )
    if not link:
        raise HTTPException(
            status_code=403,
            detail="you cant access this student"
        )

    student = (
        db.query(Student)
        .filter(Student.id==student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="student not found"
        )

    return {
        "student_name":student.full_name,

        "subjects":[
            {
                "subject_class_id": subject_class.id,
                "subject_name": subject_class.subject.subject_name
            }
            for subject_class in student.classroom.subjects
        ]
    }