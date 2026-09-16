from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from app.database import DBSession, get_db
from app.models import AIContent, Chapter, SubjectClass, Student, Teacher
from app.schemas import WorksheerResponse
from app.auth.jwt_handler import get_current_user

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Flowable
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm


router = APIRouter()


# =========================================================
# SHOW WORKSHEETS
# =========================================================

@router.get(
    "/subject-class/{chapter_id}/worksheets",
    response_model=list[WorksheerResponse]
)
async def show_worksheets(
    chapter_id: int,
    current_user = Depends(get_current_user),
    db: DBSession = Depends(get_db)
):

    subject_class = (
        db.query(SubjectClass)
        .filter(SubjectClass.id == chapter_id)
        .first()
    )

    if not subject_class:
        raise HTTPException(
            status_code=404,
            detail="Subject class not found"
        )

    # -----------------------------
    # TEACHER
    # -----------------------------

    if isinstance(current_user, Teacher):

        if subject_class.teacher_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You do not have access to these worksheets"
            )

    # -----------------------------
    # STUDENT
    # -----------------------------

    elif isinstance(current_user, Student):

        if subject_class.class_id != current_user.class_id:
            raise HTTPException(
                status_code=403,
                detail="You do not have access to these worksheets"
            )

    else:
        raise HTTPException(
            status_code=403,
            detail="You do not have access to these worksheets"
        )

    worksheets = (
        db.query(AIContent)
        .join(
            Chapter,
            AIContent.chapter_id == Chapter.id
        )
        .filter(
            Chapter.subject_class_id == chapter_id
        )
        .all()
    )

    return [
        WorksheerResponse(
            id=worksheet.chapter_id,
            chapter_name=worksheet.which_chapter.chapter_name
        )
        for worksheet in worksheets
    ]




# =========================================================
# DOCUMENT MARKERS
# =========================================================
#
# Four black squares are placed directly at the four
# corners of the page.
#
# OpenCV will later detect these four markers and use
# them as the four document corner reference points.
#
# =========================================================

def draw_document_markers(
    canvas,
    doc
):

    page_width, page_height = A4

    marker_size = 14

    canvas.setFillColor(
        colors.black
    )


    # =====================================================
    # TOP LEFT
    # =====================================================

    canvas.rect(
        0,
        page_height - marker_size,
        marker_size,
        marker_size,
        fill=1,
        stroke=0
    )


    # =====================================================
    # TOP RIGHT
    # =====================================================

    canvas.rect(
        page_width - marker_size,
        page_height - marker_size,
        marker_size,
        marker_size,
        fill=1,
        stroke=0
    )


    # =====================================================
    # BOTTOM LEFT
    # =====================================================

    canvas.rect(
        0,
        0,
        marker_size,
        marker_size,
        fill=1,
        stroke=0
    )


    # =====================================================
    # BOTTOM RIGHT
    # =====================================================

    canvas.rect(
        page_width - marker_size,
        0,
        marker_size,
        marker_size,
        fill=1,
        stroke=0
    )


# =========================================================
# ANSWER REGION FLOWABLE
# =========================================================
#
# This Flowable represents the physical answer area.
#
# ReportLab decides where it actually gets placed.
#
# drawOn() receives the actual:
#
#     x
#     y
#     page
#
# We capture those values at PDF-build time.
#
# =========================================================

class AnswerRegionFlowable(Flowable):

    def __init__(
        self,
        question_id,
        question_text,
        section,
        max_marks,
        height,
        questions_metadata,
        region_type
    ):

        Flowable.__init__(self)

        # =================================================
        # QUESTION INFO
        # =================================================

        self.question_id = question_id
        self.question_text = question_text
        self.section = section
        self.max_marks = max_marks

        # =================================================
        # REGION INFO
        # =================================================

        self.region_height = height
        self.region_width = 0
        self.region_type = region_type

        # =================================================
        # METADATA
        # =================================================

        self.questions_metadata = questions_metadata

    # =====================================================
    # REPORTLAB LAYOUT
    # =====================================================

    def wrap(self, available_width, available_height):

        self.region_width = available_width

        return available_width, self.region_height

    # =====================================================
    # DRAW ANSWER BOX
    # =====================================================

    def draw(self):

        self.canv.setStrokeColor(colors.black)
        self.canv.setLineWidth(1)

        self.canv.rect(
            0,
            0,
            self.region_width,
            self.region_height,
            stroke=1,
            fill=0
        )

    # =====================================================
    # SAVE REAL PDF COORDINATES
    # =====================================================

    def drawOn(self, canv, x, y, _sW=0):

        padding_left = 10
        padding_right = 10
        padding_bottom = 10
        padding_top = 60

        context_x = max(0, x - padding_left)
        context_y = max(0, y - padding_bottom)

        context_width = (
            self.region_width
            + padding_left
            + padding_right
        )

        context_height = (
            self.region_height
            + padding_bottom
            + padding_top
        )

        page_width, page_height = A4

        if context_x + context_width > page_width:
            context_width = page_width - context_x

        if context_y + context_height > page_height:
            context_height = page_height - context_y

        self.questions_metadata.append({

            "question_id": self.question_id,

            "page": canv.getPageNumber(),

            "type": self.region_type,

            "section": self.section,

            "question": self.question_text,

            "max_marks": self.max_marks,

            "answer_region": {

                "x": float(x),

                "y": float(y),

                "width": float(self.region_width),

                "height": float(self.region_height)
            },

            "context_region": {

                "x": float(context_x),

                "y": float(context_y),

                "width": float(context_width),

                "height": float(context_height)
            }

        })

        Flowable.drawOn(self, canv, x, y, _sW)


# =========================================================
# DOWNLOAD WORKSHEET
# =========================================================

@router.get(
    "/chapter/{chapter_id}/worksheet/download"
)
async def download_worksheet(

    chapter_id: int,

    db: DBSession = Depends(get_db)

):

    try:

        # =================================================
        # GET WORKSHEET
        # =================================================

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


        # =================================================
        # GET CHAPTER
        # =================================================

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


        # =================================================
        # WORKSHEET JSON
        # =================================================

        worksheet = content.worksheet_json


        # =================================================
        # FILE NAME
        # =================================================

        filename = (
            f"{chapter.chapter_name}"
            f"_worksheet.pdf"
        )


        # =================================================
        # CREATE PDF
        # =================================================

        doc = SimpleDocTemplate(

            filename,

            pagesize=A4,

            rightMargin=1.5 * cm,

            leftMargin=1.5 * cm,

            topMargin=1.5 * cm,

            bottomMargin=1.5 * cm
        )


        # =================================================
        # STYLES
        # =================================================

        styles = getSampleStyleSheet()

        title_style = styles["Title"]

        heading_style = styles["Heading2"]

        question_style = styles["BodyText"]

        option_style = styles["BodyText"]


        # =================================================
        # STORY
        # =================================================

        story = []


        # =================================================
        # LAYOUT METADATA
        # =================================================
        #
        # This begins empty.
        #
        # AnswerRegionFlowable will populate it during
        # doc.build() with the REAL page coordinates.
        #
        # =================================================

        layout_metadata = {

            # =============================================
            # COORDINATE SYSTEM
            # =============================================

            "coordinate_system": {

                "units": "points",

                "origin": "bottom_left",

                "page": "A4"
            },


            # =============================================
            # PAGE SIZE
            # =============================================

            "page_size": {

                "width": float(
                    A4[0]
                ),

                "height": float(
                    A4[1]
                )
            },


            # =============================================
            # MARKERS
            # =============================================

            "markers": {

                "size": 14,

                "x": 0,

                "y": 0,

                "position": "page_corners"
            },


            # =============================================
            # QUESTIONS
            # =============================================

            "questions": []
        }


        # =================================================
        # TITLE
        # =================================================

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


        # =================================================
        # STUDENT INFORMATION
        # =================================================

        story.append(

            Paragraph(
                "Name: ________________________________________________",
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
                "Date: _________________________________________________",
                question_style
            )
        )


        story.append(

            Spacer(
                1,
                0.6 * cm
            )
        )


        # =================================================
        # QUESTIONS
        # =================================================

        questions = worksheet.get(
            "questions",
            []
        )


        current_section = None


        for question in questions:


            # =============================================
            # QUESTION DATA
            # =============================================

            question_id = question.get(
                "question_id",
                ""
            )


            question_text = question.get(
                "question",
                ""
            )


            max_marks = question.get(
                "max_marks",
                1
            )


            options = question.get(
                "options"
            )


            section = question.get(
                "section",
                "Questions"
            )


            # =============================================
            # SECTION
            # =============================================

            if section != current_section:

                current_section = section


                story.append(

                    Spacer(
                        1,
                        0.4 * cm
                    )
                )


                story.append(

                    Paragraph(
                        section,
                        heading_style
                    )
                )


                story.append(

                    Spacer(
                        1,
                        0.2 * cm
                    )
                )


            # =============================================
            # QUESTION TEXT
            # =============================================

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
                    0.15 * cm
                )
            )


            # =================================================
            # DETERMINE QUESTION TYPE
            # =================================================
            #
            # For now:
            #
            # options present
            #       -> MCQ
            #
            # 1 mark
            #       -> fill blank / very short
            #
            # 2-3 marks
            #       -> short answer
            #
            # 4+ marks
            #       -> long answer
            #
            # We will refine this classification and sizing
            # later.
            #
            # =================================================

            if options:

                question_type = "mcq"

            elif max_marks == 1:

                question_type = "fill_blank"

            elif max_marks <= 3:

                question_type = "short_answer"

            else:

                question_type = "long_answer"


            # =================================================
            # MCQ OPTIONS
            # =================================================

            if question_type == "mcq":


                for index, option in enumerate(
                    options
                ):

                    letter = chr(
                        ord("A") + index
                    )


                    story.append(

                        Paragraph(

                            f"&nbsp;&nbsp;&nbsp;"
                            f"<b>{letter}.</b> "
                            f"{option}",

                            option_style
                        )
                    )


                    story.append(

                        Spacer(
                            1,
                            0.08 * cm
                        )
                    )


                # =============================================
                # ANSWER LABEL
                # =============================================

                story.append(

                    Spacer(
                        1,
                        0.08 * cm
                    )
                )


                story.append(

                    Paragraph(
                        "<b>Your Answer</b>",
                        option_style
                    )
                )


                story.append(

                    Spacer(
                        1,
                        0.08 * cm
                    )
                )


            # =================================================
            # NON-MCQ ANSWER LABEL
            # =================================================

            else:

                story.append(

                    Paragraph(
                        "<b>Your Answer</b>",
                        option_style
                    )
                )


                story.append(

                    Spacer(
                        1,
                        0.08 * cm
                    )
                )


            # =================================================
            # ANSWER BOX SIZE
            # =================================================
            #
            # These are intentionally temporary.
            #
            # We will tune these later based on the actual
            # expected answer length.
            #
            # =================================================

            if question_type == "mcq":

                answer_box_height = 40


            elif question_type == "fill_blank":

                answer_box_height = 40


            elif question_type == "short_answer":

                answer_box_height = 90


            else:

                answer_box_height = 180


            # =================================================
            # ANSWER BOX
            # =================================================

            answer_flowable = AnswerRegionFlowable(

                question_id=question_id,

                question_text=question_text,

                section=section,

                max_marks=max_marks,

                height=answer_box_height,

                questions_metadata=(
                    layout_metadata["questions"]
                ),

                region_type=question_type
            )


            story.append(

                answer_flowable
            )


            # =================================================
            # SPACING AFTER QUESTION
            # =================================================

            story.append(

                Spacer(
                    1,
                    0.30 * cm
                )
            )


        # =================================================
        # BUILD PDF
        # =================================================
        #
        # ReportLab now performs the actual layout.
        #
        # AnswerRegionFlowable.drawOn() captures:
        #
        #     page
        #     x
        #     y
        #     width
        #     height
        #
        # =================================================

        doc.build(

            story,

            onFirstPage=draw_document_markers,

            onLaterPages=draw_document_markers
        )


        # =================================================
        # SORT QUESTIONS
        # =================================================

        layout_metadata["questions"].sort(

            key=lambda item: item["question_id"]
        )


        # =================================================
        # SAVE METADATA TO DATABASE
        # =================================================

        content.worksheet_layout_json = (

            layout_metadata
        )


        db.commit()


        # =================================================
        # RETURN PDF
        # =================================================

        return FileResponse(

            path=filename,

            media_type="application/pdf",

            filename=filename
        )


    finally:

        db.close()