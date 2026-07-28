from fastapi import APIRouter
from app.schemas import TeacherDashboardResponse
from app.database import Session
from app.models import Teacher, SubjectClass

router = APIRouter()

@router.get("/teacher/{teacher_id}/dashboard", response_model=TeacherDashboardResponse)
async def teacher_dash(teacher_id: int):
    db = Session()
    try:
        teacher = (
            db.query(Teacher)
            .filter(Teacher.id==teacher_id)
            .first()
        )
        return {
            "teacher_name":teacher.full_name,

            "assignments":[

                {
                    "subject_class_id":assignment.id,
                    "class_name": assignment.classroom.class_name,
                    "subject_name": assignment.subject.subject_name
                }

                for assignment in teacher.assignments
            ]
        }

    finally:
        db.close()