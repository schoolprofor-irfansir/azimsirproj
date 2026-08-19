from fastapi import APIRouter, Depends, HTTPException
from app.schemas import NoticeResp, NoticeRequestSchema, NoticeRequestResponse
from app.auth.jwt_handler import get_current_teacher
from app.database import DBSession, get_db
from app.models import NoticeBoard, Teacher, SubjectClass, Student, NoticeRequest
from datetime import datetime

router = APIRouter()

@router.get("/notices", response_model=NoticeResp)
async def get_notices(
    db: DBSession = Depends(get_db),
    current_teacher = Depends(get_current_teacher)
):

    teacher = (
        db.query(Teacher)
        .filter(Teacher.id==current_teacher.id)
        .first()
    )

    if teacher.role == "supervisor":
        requests = (
            db.query(NoticeRequest)
            .filter(NoticeRequest.status=="PENDING")
            .all()
        )
    elif teacher.role == "teacher":
        requests = (
            db.query(NoticeRequest)
            .filter(NoticeRequest.requested_by == teacher.id).all()
        )


    request_data = [
        NoticeRequestResponse(
            request_id=request.id,
            student_id=request.requested_for,
            notice_content=request.requested_content,
            requested_by=request.requested_by,
            status=request.status,
            requested_at=request.requested_at
        )
        for request in requests
    ]

    print("RESPONSE", request_data)

    return NoticeResp(
        role=teacher.role,
        requests=request_data
    )

@router.get("/students")
async def get_studs(db: DBSession = Depends(get_db), current_teacher= Depends(get_current_teacher)):
    
    students = (
        db.query(Student)
        .join(
            SubjectClass,
            Student.class_id == SubjectClass.class_id
        )
        .filter(
            SubjectClass.teacher_id == current_teacher.id
        )
        .distinct()
        .all()
    )

    return students

@router.post("/notices")
async def publish_req(
    data: NoticeRequestSchema,
    db: DBSession = Depends(get_db),
    current_teacher = Depends(get_current_teacher),
    
):

    teacher = (
        db.query(Teacher)
        .filter(Teacher.id == current_teacher.id)
        .first()
    )

    notice_request = NoticeRequest(
        requested_by=teacher.id,
        requested_for = data.student_id,
        requested_content = data.notice_content,
        for_class = data.for_class,
        class_id = data.which_class
    )

    db.add(notice_request)
    db.commit()
    db.refresh(notice_request)

    return notice_request

@router.post("/notices/{notice_id}/publish")
async def publish_approval(
    notice_id: int,
    db: DBSession = Depends(get_db)
):
    request = (
        db.query(NoticeRequest)
        .filter(NoticeRequest.id == notice_id)
        .first()
    )

    if not request:
        raise HTTPException(
            status_code=404,
            detail="notice request not found"
        )

    if request.for_class == True:
        target_students = (
            db.query(Student)
            .filter(Student.class_id==request.class_id)
            .all()
        )

        for student in target_students:
            published = NoticeBoard(
                published_by = request.requested_by,
                target_student = student.id,
                content = request.requested_content
            )

            db.add(published)
        request.status = "PUBLISHED"
        db.commit()
        return

    published = NoticeBoard(
        published_by=request.requested_by,
        target_student=request.requested_for,
        content = request.requested_content
    )

    request.status = "PUBLISHED"
    db.add(published)
    db.commit()