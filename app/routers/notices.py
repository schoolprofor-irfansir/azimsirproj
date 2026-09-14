from fastapi import APIRouter, Depends, HTTPException
from app.schemas import NoticeResp, NoticeRequestSchema, CommentResp, NoticeRequestResponse, ParentNoticeResp, ParentRespPost
from app.auth.jwt_handler import get_current_teacher, get_current_parent
from app.database import DBSession, get_db
from app.models import NoticeBoard, ParentStudent, Teacher, SubjectClass, Student, NoticeRequest, NoticeResponse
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

    if teacher.role == "supervisor":
        pass

    else:
        assignment = db.query(SubjectClass).filter(
            SubjectClass.teacher_id==teacher.id,
            SubjectClass.class_id == data.which_class
        ).first()

        if not assignment:
            raise HTTPException(
                status_code=403,
                detail="unauthorized access denied."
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

    if notice_request.for_class==True:
        target_students = (
            db.query(Student)
            .filter(Student.class_id==notice_request.class_id)
            .all()
        )
        
        for student in target_students:
            publish = NoticeBoard(
                published_by = notice_request.requested_by,
                target_student = student.id,
                content = notice_request.requested_content,
                notice_request_id = notice_request.id
            )

            db.add(publish)
        notice_request.status = "PUBLISHED"

    else:
        publish = NoticeBoard(
            published_by = notice_request.requested_by,
            target_student = notice_request.requested_for,
            content = notice_request.requested_content,
            notice_request_id = notice_request.id
        )
        db.add(publish)
        notice_request.status="PUBLISHED"
    
    db.commit()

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

@router.get("/parent/notices/{student_id}", response_model=list[ParentNoticeResp])
async def parents_notice(
    student_id: int,
    current_parent =  Depends(get_current_parent),
    db: DBSession = Depends(get_db)
):
    notices = (
        db.query(NoticeBoard, Teacher)
        .join(
            Teacher,
            Teacher.id == NoticeBoard.published_by
        )
        .join(
            ParentStudent,
            ParentStudent.student_id == NoticeBoard.target_student
        )
        .filter(
            NoticeBoard.target_student == student_id,
            ParentStudent.parent_id == current_parent.id
        )   
        .all()
    )

    notice_bodies = []

    for notice, teacher in notices:

        notice_bodies.append(
            ParentNoticeResp(
                notice_id=notice.id,
                teacher_name=teacher.full_name,
                notice_content=notice.content,
                notice_date=notice.published_at
            )
        )

    return notice_bodies

@router.post("/parent/notices/respond", response_model=ParentRespPost)
async def submitcomment(
    data: ParentRespPost,
    db: DBSession = Depends(get_db),
    current_parent=Depends(get_current_parent)
):
    notice = (
        db.query(NoticeBoard)
        .filter(NoticeBoard.id == data.notice_id)
        .first()
    )

    if not notice:
        raise HTTPException(
            status_code=404,
            detail="Notice not found"
        )

    child = (
        db.query(ParentStudent)
        .filter(
            ParentStudent.parent_id == current_parent.id,
            ParentStudent.student_id == notice.target_student
        )
        .first()
    )

    if not child:
        raise HTTPException(
            status_code=403,
            detail="You do not have access to this notice"
        )

    check_resp = (
        db.query(NoticeResponse)
        .filter(
            NoticeResponse.notice_id == notice.id,
            NoticeResponse.parent_id == current_parent.id
        )
        .first()
    )

    if check_resp:
        raise HTTPException(
            status_code=400,
            detail="You have already commented"
        )

    comment_obj = NoticeResponse(
        publisher_id=notice.published_by,
        notice_id=notice.id,
        parent_id=current_parent.id,
        student_id=notice.target_student,
        parent_comment=data.parent_comment
    )

    db.add(comment_obj)
    db.commit()

    return comment_obj

@router.get(
    "/notices/{request_id}/comments",
    response_model=list[CommentResp]
)
async def show_comments(
    request_id: int,
    db: DBSession = Depends(get_db),
    current_teacher=Depends(get_current_teacher)
):

    request = (
        db.query(NoticeRequest)
        .filter(
            NoticeRequest.id == request_id,
            NoticeRequest.requested_by == current_teacher.id
        )
        .first()
    )

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Notice not found"
        )

    comments = (
        db.query(NoticeResponse)
        .join(
            NoticeBoard,
            NoticeResponse.notice_id == NoticeBoard.id
        )
        .filter(
            NoticeBoard.notice_request_id == request.id
        )
        .all()
    )

    return [
        CommentResp(
            parent=comment.parent.full_name,
            student=comment.student.full_name,
            comment_content=comment.parent_comment,
            commented_at=comment.commented_at
        )
        for comment in comments
    ]