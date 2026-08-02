from fastapi import APIRouter, Depends
from app.schemas import TeacherDashboardResponse
from app.auth.jwt_handler import get_current_teacher
from app.database import Session
from app.models import Teacher, SubjectClass

router = APIRouter()

@router.get("/teacher/dashboard", response_model=TeacherDashboardResponse)
async def teacher_dash(current_teacher: Teacher = Depends(get_current_teacher)):

    return {
        "teacher_name": current_teacher.full_name,

        "assignments":[
            {
                "subject_class_id": assignment.id,
                "class_name":assignment.classroom.class_name,
                "subject_name":assignment.subject.subject_name
            }

            for assignment in current_teacher.assignments
        ]
    }