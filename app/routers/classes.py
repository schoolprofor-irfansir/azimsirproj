from fastapi import APIRouter, Depends, HTTPException
from app.database import DBSession, get_db
from app.auth.jwt_handler import get_current_user, get_current_admin
from app.models import Classes, SubjectClass, Admin, Teacher
from typing import List
from app.schemas import ClassResponse, CreateClassRequest, SubjectResponse

router = APIRouter()

@router.get("/classes", response_model=List[ClassResponse])
async def get_classes(
    current_user = Depends(get_current_user),
    db: DBSession = Depends(get_db)
):
    if isinstance(current_user, (Admin)):
        classes = db.query(Classes).all()

    elif isinstance(current_user, Teacher):

        if current_user.role == "supervisor":
            classes = db.query(Classes).all()

        else:
            classes = (
                db.query(Classes)
                .join(SubjectClass, Classes.id == SubjectClass.class_id)
                .filter(SubjectClass.teacher_id == current_user.id)
                .distinct()
                .all()
            )

    else:
        raise HTTPException(
            status_code=403,
            detail="unauthorized access denied, try logging in again"
        )

    return [
        ClassResponse(
            id=classroom.id,
            class_name=classroom.class_name,
            subjects=[
                SubjectResponse(
                    id=subject_class.subject.id,
                    subject_name=subject_class.subject.subject_name
                )
                for subject_class in classroom.subjects
            ]
        )
        for classroom in classes
    ]

@router.post("/classes")
async def create_class(
    data: CreateClassRequest,
    current_admin: Admin = Depends(get_current_admin),
    db: DBSession = Depends(get_db)
):

    if not isinstance(current_admin, Admin):
        raise HTTPException(
            status_code=403,
            detail="only admins can create classes"
        )

    clas = db.query(Classes).filter(Classes.class_name == data.class_name).first()
    if clas:
        raise HTTPException(
            status_code=409,
            detail="class already exists"
        )
    new_class = Classes(
        class_name = data.class_name
    )
    db.add(new_class)
    db.commit()
    db.refresh(new_class)

    for subject_id in data.subjects:
        db.add(
            SubjectClass(
                class_id=new_class.id,
                subject_id=subject_id,
                teacher_id=None
            )
        )
    db.commit()
    return {
        "message":"class created"
}
