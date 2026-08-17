from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks
from app.schemas import AssignmentsResponse
from app.auth.jwt_handler import get_current_student
from app.database import DBSession, get_db
from app.models import Assignment, Chapter
import os
from app.services.submission import start_submission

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
            chapter_id=assignment.chapter_id,
            chapter_name=assignment.chapter.chapter_name,
            status=assignment.status,
            assigned_at=assignment.assigned_at,
            submitted_at=assignment.submitted_at
        )
        for assignment in assignments
    ]

@router.post("/student/assignments/{assignment_id}/submit")
async def submit_assignment(
    assignment_id: int,
    background_tasks: BackgroundTasks,
    files: list[UploadFile] = File(...),
    current_student = Depends(get_current_student),
    db: DBSession = Depends(get_db)
):
    assignment = (
        db.query(Assignment)
        .filter(
            Assignment.id == assignment_id,
            Assignment.student_id == current_student.id
        )
        .first()
    )

    if not assignment:
        raise HTTPException(
            status_code=404,
            detail="Assignment Not Found"
        )

    if assignment.status == "approved":
        raise HTTPException(
            status_code="400",
            detail="Assignment already approved"
        )

    if assignment.status == "checking":
        raise HTTPException(
            status_code="400",
            detail="Assignment already being checked"
        )
    
    try:
        temp_dir = f"uploads/TEMP/{assignment_id}"

        os.makedirs(
            temp_dir,
            exist_ok=True
        )

        saved_files = []

        for file in files:
            if not file.filename:
                continue

            file_path = os.path.join(
                temp_dir,
                file.filename
            )

            with open(file_path, "wb") as buffer:
                content = await file.read()

                buffer.write(content)

            saved_files.append(file_path)

        if not saved_files:
            raise HTTPException(
                status_code=400,
                detail="No files selected"
            )

        background_tasks.add_task(
            start_submission,
            assignment_id=assignment.id,
            files=saved_files
        )

        return {
            "message":"checking started"
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )