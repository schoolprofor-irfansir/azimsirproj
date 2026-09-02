from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from app.database import DBSession, get_db
from app.models import AIContent, Chapter
from app.schemas import WorksheerResponse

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
    db: DBSession = Depends(get_db)
):

    try:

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

    finally:

        db.close()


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
        region_type,
        number_of_lines=0
    ):

        Flowable.__init__(self)


        # =================================================
        # QUESTION INFORMATION
        # =================================================

        self.question_id = question_id

        self.question_text = question_text

        self.section = section

        self.max_marks = max_marks


        # =================================================
        # REGION INFORMATION
        # =================================================

        self.region_height = height

        self.region_width = 0

        self.region_type = region_type

        self.number_of_lines = number_of_lines


        # =================================================
        # METADATA LIST
        # =================================================

        self.questions_metadata = questions_metadata


    # =====================================================
    # WRAP
    # =====================================================

    def wrap(
        self,
        available_width,
        available_height
    ):

        self.region_width = available_width

        return (
            available_width,
            self.region_height
        )


    # =====================================================
    # DRAW
    # =====================================================

    def draw(self):


        # =================================================
        # MULTIPLE CHOICE
        # =================================================

        if self.region_type == "mcq":

            self.canv.setFont(
                "Helvetica",
                10
            )

            self.canv.drawString(
                0,
                self.region_height - 10,
                "Answer: ________________________________"
            )

            return


        # =================================================
        # WRITTEN ANSWER
        # =================================================

        if self.region_type == "written":

            line_spacing = (
                self.region_height /
                self.number_of_lines
            )


            for index in range(
                self.number_of_lines
            ):

                y = (
                    self.region_height
                    - (index + 1) * line_spacing
                    + 3
                )


                self.canv.setStrokeColor(
                    colors.grey
                )


                self.canv.setLineWidth(
                    0.5
                )


                self.canv.line(
                    0,
                    y,
                    self.region_width,
                    y
                )


    # =====================================================
    # DRAW ON
    # =====================================================
    #
    # This is where ReportLab gives us the REAL position
    # of the Flowable.
    #
    # =====================================================

    def drawOn(
        self,
        canv,
        x,
        y,
        _sW=0
    ):


        # =================================================
        # CONTEXT REGION PADDING
        # =================================================
        #
        # We intentionally make this larger than the
        # answer region.
        #
        # The eventual OCR crop can therefore contain:
        #
        # - question text
        # - answer text
        # - handwriting
        # - answer lines
        # - some surrounding whitespace
        #
        # This is intentional.
        #
        # =================================================

        padding_left = 10

        padding_right = 10

        padding_bottom = 10

        padding_top = 60


        # =================================================
        # CONTEXT X
        # =================================================

        context_x = max(
            0,
            x - padding_left
        )


        # =================================================
        # CONTEXT Y
        # =================================================

        context_y = max(
            0,
            y - padding_bottom
        )


        # =================================================
        # CONTEXT WIDTH
        # =================================================

        context_width = (
            self.region_width
            + padding_left
            + padding_right
        )


        # =================================================
        # CONTEXT HEIGHT
        # =================================================

        context_height = (
            self.region_height
            + padding_bottom
            + padding_top
        )


        # =================================================
        # PAGE BOUNDARY
        # =================================================

        page_width, page_height = A4


        # Don't allow the context region to extend beyond
        # the right side of the page.

        if (
            context_x
            + context_width
            > page_width
        ):

            context_width = (
                page_width
                - context_x
            )


        # Don't allow the context region to extend beyond
        # the top of the page.

        if (
            context_y
            + context_height
            > page_height
        ):

            context_height = (
                page_height
                - context_y
            )


        # =================================================
        # STORE METADATA
        # =================================================
        #
        # IMPORTANT:
        #
        # This happens during PDF generation.
        #
        # x/y/page are therefore the actual values selected
        # by ReportLab.
        #
        # =================================================

        self.questions_metadata.append({

            "question_id": self.question_id,

            "page": canv.getPageNumber(),

            "type": self.region_type,

            "section": self.section,

            "question": self.question_text,

            "max_marks": self.max_marks,


            # =============================================
            # ACTUAL ANSWER REGION
            # =============================================

            "answer_region": {

                "x": float(x),

                "y": float(y),

                "width": float(
                    self.region_width
                ),

                "height": float(
                    self.region_height
                )
            },


            # =============================================
            # EXPANDED CONTEXT REGION
            # =============================================

            "context_region": {

                "x": float(context_x),

                "y": float(context_y),

                "width": float(
                    context_width
                ),

                "height": float(
                    context_height
                )
            }
        })


        # =================================================
        # ACTUALLY DRAW THE FLOWABLE
        # =================================================

        Flowable.drawOn(
            self,
            canv,
            x,
            y,
            _sW
        )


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
        # It will be populated by AnswerRegionFlowable
        # during doc.build().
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
            # MULTIPLE CHOICE
            # =================================================

            if options:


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
                            0.06 * cm
                        )
                    )


                story.append(

                    Spacer(
                        1,
                        0.08 * cm
                    )
                )


                # =========================================
                # MCQ ANSWER REGION
                # =========================================

                answer_flowable = AnswerRegionFlowable(

                    question_id=question_id,

                    question_text=question_text,

                    section=section,

                    max_marks=max_marks,

                    height=18,

                    questions_metadata=(
                        layout_metadata["questions"]
                    ),

                    region_type="mcq"
                )


                story.append(
                    answer_flowable
                )


            # =================================================
            # WRITTEN ANSWER
            # =================================================

            else:


                # =========================================
                # NUMBER OF ANSWER LINES
                # =========================================

                if max_marks <= 1:

                    number_of_lines = 2

                elif max_marks == 2:

                    number_of_lines = 4

                elif max_marks == 3:

                    number_of_lines = 6

                elif max_marks == 4:

                    number_of_lines = 8

                else:

                    number_of_lines = 10


                # =========================================
                # LINE SPACING
                # =========================================

                line_spacing = 13


                answer_height = (
                    number_of_lines
                    * line_spacing
                )


                # =========================================
                # WRITTEN ANSWER REGION
                # =========================================

                answer_flowable = AnswerRegionFlowable(

                    question_id=question_id,

                    question_text=question_text,

                    section=section,

                    max_marks=max_marks,

                    height=answer_height,

                    questions_metadata=(
                        layout_metadata["questions"]
                    ),

                    region_type="written",

                    number_of_lines=number_of_lines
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
                    0.25 * cm
                )
            )


        # =================================================
        # BUILD PDF
        # =================================================
        #
        # THIS MUST HAPPEN BEFORE THE DATABASE COMMIT.
        #
        # ReportLab now determines the actual:
        #
        #     page
        #     x
        #     y
        #     width
        #     height
        #
        # AnswerRegionFlowable.drawOn() records them.
        #
        # =================================================

        doc.build(

            story,

            onFirstPage=draw_document_markers,

            onLaterPages=draw_document_markers
        )


        # =================================================
        # PDF IS NOW COMPLETE
        # =================================================
        #
        # layout_metadata now contains the actual positions
        # generated during PDF layout.
        #
        # =================================================


        # =================================================
        # SORT QUESTIONS
        # =================================================
        #
        # This ensures the database JSON remains in
        # question order even if ReportLab ever causes
        # unusual Flowable ordering.
        #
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