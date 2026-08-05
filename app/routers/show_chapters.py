from fastapi import APIRouter, UploadFile, File, BackgroundTasks, Depends
from app.auth.jwt_handler import get_current_user
from app.database import DBSession, get_db
from app.models import Chapter, Notes, Student, Teacher, Parent
from app.schemas import NotesResponse, ChapterNotesResp
import os
import shutil
from app.services.generate_content import generate_content

router = APIRouter()

@router.get("/chapter/{chapter_id}", response_model=ChapterNotesResp)
async def chapter(
    chapter_id: int,
    current_user= Depends(get_current_user),
    db: DBSession = Depends(get_db)
):

    chap = (
        db.query(Chapter)
        .filter(Chapter.id==chapter_id)
        .first()
    )
        
    if not chap:
        return {
            "message":"invalid chapter"
        }

    if isinstance(current_user, Teacher):
        role = "teacher"

    elif isinstance(current_user, Student):
        role = "student"     

    elif isinstance(current_user, Parent):
        role = "parent"

    return {
        "role":role,
        "chapter_name":chap.chapter_name,
        "is_finalized":chap.is_finalized
    }

@router.get("/chapter/{chapter_id}/notes", response_model=list[NotesResponse])
async def get_notes(
    chapter_id: int,
    db: DBSession = Depends(get_db)
):
    try:
        notes = (
            db.query(Notes)
            .filter(Notes.chapter_id==chapter_id)
            .all()
        )
        return notes
    
    finally:
        db.close()

@router.post("/chapter/{chapter_id}/upload")
async def upload_notes(
    chapter_id: int,
    db: DBSession = Depends(get_db),
    files: list[UploadFile] = File(...)
):
    try:
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        path = os.path.join(
            BASE_DIR,
            "uploads",
            f"chapter_{chapter_id}"
        )
        os.makedirs(path, exist_ok=True)

        for file in files:
            filename = file.filename

            relative_path = os.path.join(
                f"chapter_{chapter_id}",
                filename
            )

            absolute_path = os.path.join(
                path,
                filename
            )

            with open(absolute_path, "wb") as buffer:

                shutil.copyfileobj(
                    file.file,
                    buffer
                )

            note = Notes(
                chapter_id=chapter_id,
                filepath=relative_path
            )

            db.add(note)
        db.commit()

    finally:
        db.close()

@router.delete("/notes/{note_id}")
async def delete_note(
    note_id: int,
    db: DBSession = Depends(get_db)
):
    try:
        note = (
            db.query(Notes)
            .filter(Notes.id==note_id)
            .first()
        )

        if not note:
            return {
                "message":"note doesnt exist"
            }

        db.delete(note)
        db.commit()
    finally:
        db.close()

@router.put("/chapter/{chapter_id}/finalize")
async def finalize_chapter(
    chapter_id: int,
    background_tasks: BackgroundTasks,
    db: DBSession = Depends(get_db),
):
    try:
        chap = (
            db.query(Chapter)
            .filter(Chapter.id==chapter_id)
            .first()
        )

        if not chap:
            return {
                "message":"chapter doesnt exist"
            }

        chap.is_finalized = True
        chap.generated_status = "PROCESSING"
        db.commit()
        background_tasks.add_task(
            generate_content,
            chapter_id
        )
        return {
            "message":"Generation started"
        }
    finally:
        db.close()