from fastapi import APIRouter, Depends
from app.models import Student, Classes, PermissionSlip, PermissionBoard
from app.database import DBSession, get_db
from app.schemas import SlipPost
from app.auth.jwt_handler import get_current_teacher
from datetime import datetime

router = APIRouter()

@router.post("/permission-slips")
async def post_slip(
    data: SlipPost,
    current_teacher = Depends(get_current_teacher),
    db: DBSession = Depends(get_db)
):
    if data.for_class == True:
        slip = PermissionSlip(
            created_by=current_teacher.id,
            content = data.content,
            which_class = data.which_class,
            created_at = datetime.utcnow(),
            for_class = True
        )

        db.add(slip)
        db.commit()
        db.refresh(slip)



        students = (
            db.query(Student)
            .filter(Student.class_id == data.which_class)
            .all()
        )
        
        for student in students:
            submission = PermissionBoard(
                teacher_id = current_teacher.id,
                target_stud = student.id,
                content = data.content,
                permission_slip_id = slip.id,
                expiry = data.expiry
            )

            db.add(submission)
        db.commit()
        return 
    else:
        slip = PermissionSlip(
            created_by = current_teacher.id,
            content = data.content,
            target_student = data.target_student,
        )

        db.add(slip)
        db.commit()

        submission = PermissionBoard(
            target_stud = data.target_student,
            content = data.content,
            teacher_id = current_teacher.id,
            permission_slip_id = slip.id,
            expiry = data.expiry
        )

        db.add(submission)
        db.commit()

    return 