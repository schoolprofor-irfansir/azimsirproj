from fastapi import APIRouter
from app.database import Session
from app.models import Classes
from typing import List
from app.schemas import ClassResponse, CreateClassRequest

router = APIRouter()

@router.get("/classes", response_model=List[ClassResponse])
async def get_classes():
    db = Session()

    try:
        classes = db.query(Classes).all()
        return classes
    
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
    finally:
        db.close() 
