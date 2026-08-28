from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from app.database import DBSession, get_db
from app.models import AIContent, Chapter, SubjectClass, Assignment, Student
from app.schemas import WorksheerResponse
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm

from app.auth.jwt_handler import get_current_teacher
import json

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
async def download_worksheet(
    chapter_id: int,
    db: DBSession = Depends(get_db)
):

    try:

        content = (
            db.query(AIContent)
            .filter(
                AIContent.chapter_id == chapter_id
            )
            .first()
        )

        if not content:

            raise HTTPException(
                status_code=404,
                detail="Worksheet not found"
            )

        if not content.worksheet_json:

            raise HTTPException(
                status_code=404,
                detail="Worksheet content is empty"
            )

        chapter = (
            db.query(Chapter)
            .filter(
                Chapter.id == chapter_id
            )
            .first()
        )

        if not chapter:

            raise HTTPException(
                status_code=404,
                detail="Chapter not found"
            )

        worksheet = content.worksheet_json

        filename = (
            f"{chapter.chapter_name}_worksheet.pdf"
        )

        doc = SimpleDocTemplate(
            filename,

            pagesize=A4,

            rightMargin=1.5 * cm,
            leftMargin=1.5 * cm,
            topMargin=1.5 * cm,
            bottomMargin=1.5 * cm
        )

        styles = getSampleStyleSheet()

        title_style = styles["Title"]

        heading_style = styles["Heading2"]

        question_style = styles["BodyText"]

        option_style = styles["BodyText"]

        story = []

        title = worksheet.get(
            "title",
            "Worksheet"
        )

        story.append(
            Paragraph(
                title,
                title_style
            )
        )

        story.append(
            Spacer(
                1,
                0.5 * cm
            )
        )

        story.append(
            Paragraph(
                "Name: ________________________________",
                question_style
            )
        )

        story.append(
            Spacer(
                1,
                0.2 * cm
            )
        )

        story.append(
            Paragraph(
                "Date: _________________________________",
                question_style
            )
        )

        story.append(
            Spacer(
                1,
                0.6 * cm
            )
        )

        questions = worksheet.get(
            "questions",
            []
        )

        current_section = None

        for question in questions:

            section = question.get(
                "section",
                "questions"
            )
            if section != current_section:
                current_section = section

                section_titles = {
                    "multiple_choice":
                        "Section A — Multiple Choice",

                    "fill_in_the_blanks":
                        "Section B — Fill in the Blanks",

                    "short_answer":
                        "Section C — Short Answer",

                    "long_answer":
                        "Section D — Long Answer"
                }

                section_title = (
                    section_titles.get(
                        section,
                        section.replace(
                            "_",
                            " "
                        ).title()
                    )
                )
                story.append(
                    Spacer(
                        1,
                        0.4 * cm
                    )
                )
                story.append(
                    Paragraph(
                        section_title,
                        heading_style
                    )
                )
                story.append(
                    Spacer(
                        1,
                        0.2 * cm
                    )
                )
            question_id = question.get(
                "question_id"
            )

            question_text = question.get(
                "question",
                ""
            )

            max_marks = question.get(
                "max_marks",
                0
            )

            question_line = (
                f"<b>{question_id}.</b> "
                f"{question_text} "
                f"<b>[{max_marks} marks]</b>"
            )

            story.append(
                Paragraph(
                    question_line,
                    question_style
                )
            )

            story.append(
                Spacer(
                    1,
                    0.12 * cm
                )
            )

            if section == "multiple_choice":

                options = (
                    question.get(
                        "options"
                    ) or []
                )

                for index, option in enumerate(
                    options
                ):
                    letter = chr(
                        ord("A") + index
                    )

                    story.append(
                        Paragraph(
                            f"&nbsp;&nbsp;&nbsp;"
                            f"{letter}. {option}",
                            option_style
                        )
                    )

                    story.append(
                        Spacer(
                            1,
                            0.05 * cm
                        )
                    )

            elif section == "fill_in_the_blanks":
                story.append(
                    Paragraph(
                        "Answer: "
                        "________________________________________",
                        question_style
                    )
                )

            elif section == "short_answer":
                for _ in range(3):
                    story.append(
                        Paragraph(
                            "____________________________________________________________",
                            question_style
                        )
                    )

                    story.append(
                        Spacer(
                            1,
                            0.08 * cm
                        )
                    )

            elif section == "long_answer":
                for _ in range(7):
                    story.append(
                        Paragraph(
                            "____________________________________________________________",
                            question_style
                        )
                    )
                    story.append(
                        Spacer(
                            1,
                            0.08 * cm
                        )
                    )
            story.append(
                Spacer(
                    1,
                    0.3 * cm
                )
            )
        doc.build(
            story
        )
        return FileResponse(
            path=filename,
            media_type="application/pdf",
            filename=filename
        )
    finally:
        db.close()