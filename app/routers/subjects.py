from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from app.models import Subjects, SubjectClass
from app.database import Session
from app.auth.jwt_handler import get_current_admin
from app.schemas import CreateSubjectRequest, SubjectResponse


router = APIRouter()

@router.get("/subjects", response_model=list[SubjectResponse])
async def get_subjects(current_admin = Depends(get_current_admin)):
    db = Session()

    try:
        subjects = (
            db.query(Subjects)
            .order_by(Subjects.subject_name)
            .all()
        )

        return [
            SubjectResponse(
                id=subject.id,
                subject_name=subject.subject_name
            )
            for subject in subjects
        ]
    finally:
        db.close()

@router.post("/subjects", response_model=SubjectResponse, status_code=201)
async def create_subject(
    data: CreateSubjectRequest,
    current_admin = Depends(get_current_admin)
):
    name = data.subject_name.strip()

    if not name:
        raise HTTPException(
            status_code=422,
            detail="subject name cannot be empty"
        )

    db = Session()

    try:
        existing = (
            db.query(Subjects)
            .filter(func.lower(Subjects.subject_name) == name.lower())
            .first()
        )

        if existing:
            raise HTTPException(
                status_code=409,
                detail="subject already exists"
            )

        subject = Subjects(
            subject_name=name
        )

        db.add(subject)
        db.commit()
        db.refresh(subject)

        return SubjectResponse(
            id=subject.id,
            subject_name=subject.subject_name
        )
    finally:
        db.close()
