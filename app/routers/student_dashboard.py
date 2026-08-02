from fastapi import APIRouter, Depends
from app.database import DBSession
from app.auth.jwt_handler import get_current_student
from app.schemas import StudentDashboardResp
from app.models import Student

router = APIRouter()

@router.get("/student/dashboard", response_model=StudentDashboardResp)
async def student_page(current_student: Student = Depends(get_current_student)):
    return {
        "student_name": current_student.full_name,

        "subjects":[
            {
                "subject_class_id": subject_class.id,
                "subject_name": subject_class.subject.subject_name
            }
            for subject_class in current_student.classroom.subjects
        ]
    }