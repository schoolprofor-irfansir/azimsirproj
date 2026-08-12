from fastapi import APIRouter, Depends
from app.schemas import AssignmentsResponse
from app.auth.jwt_handler import get_current_student
from app.database import DBSession, get_db
from app.models import Assignment, Chapter

router = APIRouter()

@router.get("/student/assignments/subject-class/{subject_class_id}", response_model=list[AssignmentsResponse])
async def get_assignments(
    subject_class_id: int,
    current_student = Depends(get_current_student),
    db: DBSession = Depends(get_db)
):
    assignments = (
        db.query(Assignment)
        .filter(
            Assignment.student_id==current_student.id,
            Chapter.subject_class_id == subject_class_id
        )
        .all()
    )

    return [
        AssignmentsResponse(
            id=assignment.id,
            chapter_name=assignment.chapter.chapter_name,
            status=assignment.status,
            assigned_at=assignment.assigned_at,
            submitted_at=assignment.submitted_at
        )
        for assignment in assignments
    ]