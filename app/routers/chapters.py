from fastapi import APIRouter, Depends, HTTPException
from app.schemas import ChaptersResponse, CreateChapter
from app.database import Session
from app.models import Chapter, Teacher, Student, SubjectClass, Parent
from app.auth.jwt_handler import get_current_user, get_current_teacher
from app.database import DBSession, get_db

router = APIRouter()

@router.get("/chapters/{subject_class_id}", response_model=ChaptersResponse)
async def get_chapters(
    subject_class_id: int,
    current_user= Depends(get_current_user),
    db: DBSession = Depends(get_db),
):
    subject_class = (
        db.query(SubjectClass)
        .filter(SubjectClass.id == subject_class_id)
        .first()
    )

    if not subject_class:
        raise HTTPException(
            status_code=404,
            detail="subject not found"
        )
    
    if isinstance(current_user, Teacher):
        role = "teacher"
        if subject_class.teacher_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You are not assigned to this subject"
            )

    elif isinstance(current_user, Student):
        role = "student"
        if subject_class.class_id != current_user.class_id:
            raise HTTPException(
                status_code=403,
                detail="You dont have access to this subject"
            )

    elif isinstance(current_user, Parent):
        role = "parent"

        if not any(
            child.student.class_id == subject_class.class_id
            for child in current_user.children
        ):
            raise HTTPException(
                status_code=403,
                detail="You dont have access to this subject"
            )
        
    return {
        "role": role,
        "chapters":[
            {
                "id": chapter.id,
                "chapter_name": chapter.chapter_name,
                "is_finalized": chapter.is_finalized
            }
            for chapter in subject_class.chapters
        ]
    }

@router.post("/chapters", response_model=CreateChapter)
async def create_chapter(
    data: CreateChapter,
    db: DBSession = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    subject_class = (
        db.query(SubjectClass)
        .filter(SubjectClass.id == data.subject_class_id)
        .first()
    )

    if not subject_class:
        raise HTTPException(
            status_code=404,
            detail="Subject class not found"
        )

    if subject_class.teacher_id != current_teacher.id:
        raise HTTPException(
            status_code=403,
            detail="You are not assigned to this subject"
        )

    chapter = (
        db.query(Chapter)
        .filter(
            Chapter.chapter_name == data.chapter_name,
            Chapter.subject_class_id == data.subject_class_id
        )
        .first()
    )

    if chapter:
        return {
            "message": "chapter already exists"
        }

    new_chapter = Chapter(
        chapter_name=data.chapter_name,
        subject_class_id=data.subject_class_id,
        is_finalized=False
    )

    db.add(new_chapter)
    db.commit()
    db.refresh(new_chapter)

    return new_chapter
    
