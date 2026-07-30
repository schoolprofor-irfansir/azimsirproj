from fastapi import APIRouter
from app.schemas import ChapterResponse, CreateChapter
from app.database import Session
from app.models import Chapter

router = APIRouter()

@router.get("/chapters/{chapter_id}", response_model=list[ChapterResponse])
async def get_chapters(chapter_id:int):
    db = Session()
    try:
        chapters = (
            db.query(Chapter)
            .filter(Chapter.subject_class_id == chapter_id)
        ).all()
        return chapters
    finally:
        db.close()

@router.post("/chapters", response_model=CreateChapter)
async def create_chapter(data: CreateChapter):
    db = Session()
    try:
        chapter = (
            db.query(Chapter)
            .filter(Chapter.chapter_name==data.chapter_name)
            .first()
        )

        if chapter:
            return {
                "message":"chapter already exists"
            }

        new_chapter = Chapter(
            chapter_name=data.chapter_name,
            subject_class_id=data.subject_class_id,
            is_finalized=False
        )

        db.add(new_chapter)
        db.commit()
        return new_chapter
    finally:
        db.close()
    
