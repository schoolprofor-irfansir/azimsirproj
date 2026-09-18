from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks
from app.schemas import AssignmentsResponse, TeacherDashboardResponse
from app.auth.jwt_handler import get_current_student, get_current_teacher
from app.database import DBSession, get_db
from app.models import Assignment, Chapter, SubjectClass, Student, AIContent
import os
from app.services.submission import start_submission
from datetime import datetime

router = APIRouter()

@router.post("/subject-class/{subject_class_id}/worksheets/{chapter_id}/assign")
async def assign_work(
    subject_class_id: int,
    chapter_id: int,
    current_teacher= Depends(get_current_teacher),
    db: DBSession = Depends(get_db)
):
    subjectclass = (
        db.query(SubjectClass)
        .filter(
            SubjectClass.id == subject_class_id,
            SubjectClass.teacher_id == current_teacher.id
        )
        .first()
    )

    if not subjectclass:
        raise HTTPException(
            status_code=403,
            detail="subject class not found"
        )

    chapter = (
        db.query(Chapter)
        .filter(
            Chapter.id == chapter_id,
            Chapter.subject_class_id == subjectclass.id
        )
        .first()
    )

    if not chapter:
        raise HTTPException(
            status_code=404,
            detail="Worksheet chapter not found"
        )

    aicontent = (
        db.query(AIContent)
        .filter(AIContent.chapter_id==chapter.id)
        .first()
    )

    if not aicontent:
        raise HTTPException(
            status_code=404,
            detail="Worksheet not found"
        )

    students = (
        db.query(Student)
        .filter(Student.class_id==subjectclass.class_id)
        .all()
    )

    assignments = []

    for student in students:

        existing = (
            db.query(Assignment)
            .filter(
                Assignment.ai_content_id == aicontent.id,
                Assignment.student_id == student.id
            )
            .first()
        )

        if existing:
            continue

        assign = Assignment(
            ai_content_id=aicontent.id,
            chapter_id=chapter.id,
            student_id=student.id,
            teacher_id=current_teacher.id,
            status="pending"
        )

        db.add(assign)
        assignments.append(assign)

    db.commit()


    return {
        "message": "Worksheet assigned successfully",
        "assigned_count": len(assignments)
    }
    

@router.get("/teacher/your_classes", response_model=TeacherDashboardResponse)
async def get_classes(
    db: DBSession = Depends(get_db),
    current_teacher = Depends(get_current_teacher)
):
    classes = (
        db.query(SubjectClass)
        .filter(SubjectClass.teacher_id == current_teacher.id)
        .all()
    )

    assignments = []
    for assignment in classes:
        assignments.append(
            {
                "subject_class_id": assignment.id,
                "class_name": assignment.classroom.class_name,
                "subject_name": assignment.subject.subject_name
            }
        )

    return TeacherDashboardResponse(
        teacher_name=current_teacher.full_name,
        assignments=assignments,
        parent_actions=[]
    )

@router.get("/student/assignments/subject-class/{subject_class_id}", response_model=list[AssignmentsResponse])
async def get_assignments(
    subject_class_id: int,
    current_student = Depends(get_current_student),
    db: DBSession = Depends(get_db)
):
    assignments = (
        db.query(Assignment)
        .join(Chapter, Assignment.chapter_id == Chapter.id)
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

    if assignment.status == "passed":
        raise HTTPException(
            status_code=400,
            detail="Assignment already approved"
        )

    if assignment.status == "checking":
        raise HTTPException(
            status_code=400,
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

        assignment.status = "checking"
        assignment.submitted_at = datetime.utcnow()
        db.commit()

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