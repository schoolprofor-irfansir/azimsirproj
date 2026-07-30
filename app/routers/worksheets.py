from fastapi import APIRouter
from app.database import Session
from app.models import AIContent, Chapter

router = APIRouter()

@router.get("/subject-class/{chapter_id}/worksheets")
async def show_worksheets(chapter_id: int):

    db = Session()
    try:
        worksheets = (
            db.query(AIContent)
            .all()
            )

        return worksheets
    finally:
        db.close()
