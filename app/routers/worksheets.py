from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from app.database import DBSession, get_db
from app.models import AIContent, Chapter, SubjectClass, Assignment, Student
from app.schemas import WorksheerResponse
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from app.auth.jwt_handler import get_current_teacher

router = APIRouter()

@router.get("/subject-class/{chapter_id}/worksheets", response_model=list[WorksheerResponse])
async def show_worksheets(chapter_id: int, db: DBSession = Depends(get_db)):

    try:
        worksheets = (
            db.query(AIContent)
            .join(Chapter, AIContent.chapter_id == Chapter.id)
            .filter(Chapter.subject_class_id == chapter_id)
            .all()
        )

        return [
            WorksheerResponse(
                id=worksheet.chapter_id,
                chapter_name=worksheet.which_chapter.chapter_name
            )
            for worksheet in worksheets
        ]
    finally:
        db.close()

@router.get("/chapter/{chapter_id}/worksheet/download")
async def download_worksheet(chapter_id: int, db: DBSession = Depends(get_db)):
    try:
        content = (
            db.query(AIContent)
            .filter(AIContent.chapter_id==chapter_id)
            .first()
        )
        filename = f"{content.which_chapter.chapter_name}_worksheet.pdf"
        doc = SimpleDocTemplate(filename)
        styles = getSampleStyleSheet()

        story = []

        lines = content.marksheet.split("\n")

        for line in lines:
            line = line.replace("<br>", "")
            line = line.replace("<br/>", "")
            line = line.replace("<br />", "")



            if line.strip():
                story.append(
                    Paragraph(line, styles["BodyText"])
                )
        
        doc.build(story)

        return FileResponse( 
            path=filename,
            media_type="application/pdf",
            filename=f"{content.which_chapter.chapter_name}_worksheet.pdf"
        )
    finally:
        db.close()

@router.post("/subject-class/{subject_class_id}/worksheets/{chapter_id}/assign")
async def assign_work(
    subject_class_id: int,
    chapter_id: int,
    current_teacher =  Depends(get_current_teacher),
    db: DBSession = Depends(get_db)
):
    subjectclass = db.query(SubjectClass).filter(
        SubjectClass.id == subject_class_id
    ).first()

    chapter = db.query(Chapter).filter(
        Chapter.id == chapter_id
    ).first()

    ai_content = db.query(AIContent).filter(
        AIContent.chapter_id == chapter_id
    ).first()

    students = db.query(Student).filter(
        Student.class_id == subjectclass.class_id
    ).all()

    for student in students:
        existing = db.query(Assignment).filter(
            Assignment.ai_content_id == ai_content.id,
            Assignment.student_id == student.id
        ).first()
        if existing:
            continue 
        assignment = Assignment(
            ai_content_id=ai_content.id,
            chapter_id=chapter.id,
            student_id=student.id,
            teacher_id=current_teacher.id,
            status="pending"
        )

        db.add(assignment)

    db.commit()