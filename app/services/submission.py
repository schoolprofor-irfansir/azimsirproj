from app.database import Session
from app.models import Assignment

def start_submission(assignment_id: int, files: list):

    db = Session()

    try:
        check_assignment = (
            db.query(Assignment)
            .filter(Assignment.id==assignment_id)
            .first()
        )

        if not check_assignment:
            return {
                "message":"assignment not found"
            }

        state = {
            "assignment_id":check_assignment.id,
            "ai_content_id": check_assignment.ai_content_id,
            "submission_file":files
        }

    finally:
        db.close()