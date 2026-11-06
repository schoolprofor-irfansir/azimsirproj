from fastapi import APIRouter, Depends, HTTPException
from app.models import (
    Student, 
    ParentStudent, 
    Users, 
    Notification, 
    SubjectClass, 
    PermissionSlip, 
    PermissionBoard, 
    Teacher, 
    PermissionResp
)
from app.database import DBSession, get_db
from app.schemas import (
    SlipPost, 
    ParentPermissionSchema, 
    slipResponses, 
    ParentSlipResponse, 
    TeacherSlips
)
from app.auth.jwt_handler import get_current_teacher, get_current_parent
from datetime import datetime
from app.services.notifications import create_notification

router = APIRouter()

@router.post("/permission-slips")
async def post_slip(
    data: SlipPost,
    current_teacher=Depends(get_current_teacher),
    db: DBSession = Depends(get_db)
):
    if data.for_class:
        # Make sure this teacher is actually assigned to this class
        assignment = (
            db.query(SubjectClass)
            .filter(
                SubjectClass.teacher_id == current_teacher.id,
                SubjectClass.class_id == data.which_class
            )
            .first()
        )

        if not assignment:
            raise HTTPException(
                status_code=403,
                detail="You are not assigned to this class"
            )

        slip = PermissionSlip(
            created_by=current_teacher.id,
            content=data.content,
            which_class=data.which_class,
            created_at=datetime.utcnow(),
            for_class=True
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
            if not student.parents:
                continue

            parent_user_for_class = student.parents[0].parent.user_parent

            if not parent_user_for_class:
                continue

            submission = PermissionBoard(
                teacher_id=current_teacher.id,
                target_stud=student.id,
                content=data.content,
                permission_slip_id=slip.id,
                expiry=data.expiry,
                user_id=parent_user_for_class[0].id
            )

            db.add(submission)
            db.flush()

            create_notification(
                db=db,
                user_id=submission.user_id,
                passed_title="PERMISSION SLIP",
                passed_message=data.content,
                passed_type="PERMISSION SLIP",
                link=f"/static/parent_permission.html?student_id={student.id}&slip_id={submission.id}"
            )

        db.commit()
        return

    else:
        student = (
            db.query(Student)
            .filter(Student.id == data.target_student)
            .first()
        )

        if not student:
            raise HTTPException(
                status_code=404,
                detail="Student not found"
            )

        # Make sure this teacher teaches the student's class
        assignment = (
            db.query(SubjectClass)
            .filter(
                SubjectClass.teacher_id == current_teacher.id,
                SubjectClass.class_id == student.class_id
            )
            .first()
        )

        if not assignment:
            raise HTTPException(
                status_code=403,
                detail="You are not assigned to this student's class"
            )

        if not student.parents:
            raise HTTPException(
                status_code=400,
                detail="Student has no parent linked"
            )

        parent_user = student.parents[0].parent.user_parent

        if not parent_user:
            raise HTTPException(
                status_code=400,
                detail="Parent has no user account"
            )

        slip = PermissionSlip(
            created_by=current_teacher.id,
            content=data.content,
            target_student=data.target_student,
            for_class=False
        )

        db.add(slip)
        db.commit()
        db.refresh(slip)

        submission = PermissionBoard(
            target_stud=data.target_student,
            user_id=parent_user[0].id,
            content=data.content,
            teacher_id=current_teacher.id,
            permission_slip_id=slip.id,
            expiry=data.expiry
        )

        db.add(submission)
        db.flush()

        create_notification(
            db=db,
            user_id=submission.user_id,
            passed_title="PERMISSION SLIP",
            passed_message=data.content,
            passed_type="PERMISSION SLIP",
            link=f"/static/parent_permission.html?student_id={data.target_student}&slip_id={submission.id}"
        )
        db.commit()

        return

@router.get("/parent/permissions/{student_id}/{slip_id}",response_model=ParentPermissionSchema)
async def load_parent_notice(
    student_id: int,
    slip_id: int,
    current_parent = Depends(get_current_parent),
    db: DBSession = Depends(get_db)
):
    permissions = (
        db.query(PermissionBoard)
        .join(
            ParentStudent,
            ParentStudent.student_id == PermissionBoard.target_stud
        )
        .filter(
            PermissionBoard.id==slip_id,
            PermissionBoard.target_stud == student_id,
            ParentStudent.parent_id == current_parent.id
        )
        .first()
    )

    if not permissions:
        raise HTTPException(
            status_code=404,
            detail="Permission slip not found"
        )

    teacher = (
        db.query(Teacher)
        .filter(Teacher.id==permissions.teacher_id)
        .first()
    )

    return ParentPermissionSchema(
        content=permissions.content,
        teacher_name=teacher.full_name,
        expiry_date=str(permissions.expiry),
        posted_at=str(permissions.created_at),
        child_name=permissions.student.full_name,
        class_name=permissions.student.classroom.class_name
    )

@router.post("/parent/permissions/respond")
async def slip_respond(
    data: ParentSlipResponse,
    current_parent=Depends(get_current_parent),
    db: DBSession = Depends(get_db)
):
    perm_slip = (
        db.query(PermissionBoard)
        .join(
            ParentStudent,
            ParentStudent.student_id == PermissionBoard.target_stud
        )
        .filter(
            PermissionBoard.id == data.slip_id,
            ParentStudent.parent_id == current_parent.id
        )
        .first()
    )

    if not perm_slip:
        raise HTTPException(
            status_code=404,
            detail="Permission slip not found"
        )

    chk_response = (
        db.query(PermissionResp)
        .filter(
            PermissionResp.slip == perm_slip.id,
            PermissionResp.parent_id == current_parent.id
        )
        .first()
    )

    if chk_response:
        raise HTTPException(
            status_code=409,
            detail="You have already responded"
        )

    response = PermissionResp(
        slip=perm_slip.id,
        response=data.response,
        parent_id=current_parent.id
    )

    db.add(response)
    db.commit()

    return {
        "message": "Response submitted successfully"
    }

@router.post("/teacher/dashboard/actions/mark-seen")
async def mark_parent_action_seen(
    current_teacher = Depends(get_current_teacher),
    db: DBSession = Depends(get_db)
):
    now = datetime.utcnow()

    responses = (
        db.query(PermissionResp)
        .join(
            PermissionBoard,
            PermissionResp.slip == PermissionBoard.id
        )
        .filter(
            PermissionBoard.teacher_id ==
            current_teacher.id,
            PermissionResp.seen_at.is_(None)
        )
        .all()
    )

    for response in responses:

        response.seen_at = now

    db.commit()

    return {
        "message":"parent actions marked seen",
        "count": len(responses)
    }

@router.get("/teacher/permissionslips", response_model=list[TeacherSlips])
async def show_prev_slips(
    current_teacher = Depends(get_current_teacher),
    db: DBSession = Depends(get_db)
):

    slips = (
        db.query(PermissionSlip)
        .filter(PermissionSlip.created_by==current_teacher.id)
        .all()
    )

    if not slips:
        raise HTTPException(
            status_code=400,
            detail="no slips uploaded until now"
        )

    list_o_slips = []

    for slip in slips:
        list_o_slips.append(
            TeacherSlips(
                slip_id=slip.id,
                slip_content=slip.content,
                upload_date=str(slip.created_at)
            )
        )

    return list_o_slips

@router.get("/teacher/{slip_id}/responses", response_model=list[slipResponses])
async def responses(
    slip_id: int,
    current_teacher = Depends(get_current_teacher),
    db: DBSession = Depends(get_db)
):

    permission_slip = (
        db.query(PermissionSlip)
        .filter(
            PermissionSlip.id == slip_id,
            PermissionSlip.created_by == current_teacher.id
        )
        .first()
    )

    if not permission_slip:

        raise HTTPException(
            status_code=404,
            detail="Permission slip not found"
        )

    boards = (
        db.query(PermissionBoard)
        .filter(
            PermissionBoard.permission_slip_id == slip_id
        )
        .all()
    )

    responses_list = []

    for board in boards:

        responses = (
            db.query(PermissionResp)
            .filter(
                PermissionResp.slip == board.id
            )
            .all()
        )

        for response in responses:

            responses_list.append(
                slipResponses(
                    parent_name=response.parent.full_name,
                    student_name=response.slip_obj.student.full_name,
                    response=response.response,
                    responded_at=str(response.responded_at)
                )
            )

    return responses_list