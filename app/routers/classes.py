from fastapi import APIRouter
from app.database import Session
from app.models import Classes, SubjectClass
from typing import List
from app.schemas import ClassResponse, CreateClassRequest

router = APIRouter()

@router.get("/classes", response_model=List[ClassResponse])
async def get_classes():
    db = Session()

    try:
        classes = db.query(Classes).all()

        responses = []

        for classroom in classes:
            responses.append({
                "id":classroom.id,
                "class_name": classroom.class_name,
                "subjects":[
                    {
                        "id":subject.subject.id,
                        "subject_name":subject.subject.subject_name
                    }

                    for subject in classroom.subjects
                ]
            })
        return responses
    finally:
        db.close()

@router.post("/classes")
async def create_class(data: CreateClassRequest):
    db = Session()

    try:
        clas = db.query(Classes).filter(Classes.class_name == data.class_name).first()
        if clas:
            return {
                "message":"class already exists"
            }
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
    finally:
        db.close() 
