from app.database import Session
from app.models import Assignment
from .graph import assignment_check
import traceback

def start_submission(
    assignment_id: int,
    files: list[str]
):

    db = Session()

    assignment = None

    try:

        # ============================================
        # GET ASSIGNMENT
        # ============================================

        assignment = (
            db.query(Assignment)
            .filter(
                Assignment.id == assignment_id
            )
            .first()
        )

        if not assignment:

            raise RuntimeError(
                f"Assignment {assignment_id} not found"
            )

        # ============================================
        # GET AI CONTENT
        # ============================================

        ai_content = assignment.aicontent

        if not ai_content:

            raise RuntimeError(
                f"AIContent not found for assignment "
                f"{assignment_id}"
            )

        worksheet_json = (
            ai_content.worksheet_json
        )

        worksheet_layout_json = (
            ai_content.worksheet_layout_json
        )

        if not worksheet_json:

            raise RuntimeError(
                "Worksheet JSON is missing"
            )

        if not worksheet_layout_json:

            raise RuntimeError(
                "Worksheet layout JSON is missing"
            )

        # ============================================
        # SET CHECKING
        # ============================================

        assignment.status = "checking"

        db.commit()

        # ============================================
        # BUILD STATE
        # ============================================

        state = {

            "assignment_id":
                assignment.id,

            "ai_content_id":
                assignment.ai_content_id,

            "submission_file":
                files,

            "worksheet_json":
                worksheet_json,

            "worksheet_layout_json":
                worksheet_layout_json,

            "normalized_pages":
                [],

            "question_crops":
                [],

            "debug_page_paths":
                [],

            "ocr_results":
                [],

            "student_answers":
                [],

            "evaluation_results":
                [],

            "ai_feedback":
                "",

            "status":
                "processing",

            "error":
                None
        }

        # ============================================
        # RUN GRAPH
        # ============================================

        print(
            ">>> STARTING ASSIGNMENT GRAPH"
        )

        print(
            "Assignment ID:",
            assignment.id
        )

        print(
            "Files:",
            files
        )

        result = assignment_check.invoke(
            state
        )

        print(
            ">>> ASSIGNMENT GRAPH FINISHED"
        )

        print(
            "Result:",
            result
        )

    except Exception as e:

        db.rollback()

        if assignment is not None:

            assignment.status = "failed"

            db.commit()

        print(
            f"Assignment processing failed: {e}"
        )

        traceback.print_exc()

    finally:

        db.close()