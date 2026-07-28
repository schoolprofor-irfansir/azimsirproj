from fastapi import APIRouter
from app.models import Subjects, SubjectClass
from app.database import Session


router = APIRouter()

@router.get("/subjects")
async def get_subjects():
    db = Session()

    try:
        return db.query(Subjects).all()
    finally:
        db.close()