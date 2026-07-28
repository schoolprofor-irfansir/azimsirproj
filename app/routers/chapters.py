from fastapi import APIRouter
from app.schemas import ChapterResponse
from app.database import Session
from app.models import Chapter

router = APIRouter()

@router.get("/chapters/{chapter_id}", response_model=ChapterResponse)
async def get_chapters(chapter_id:int):
    db = Session()
    try:
        chapters = (
            db.query(Chapter)
            .filter(Chapter.subject_class_id == Chapter.subject_class)
        )
    finally:
        db.close()
