from fastapi import APIRouter, Depends
from app.schemas import TeacherDashboardResponse, ParentAction
from app.auth.jwt_handler import get_current_teacher
from app.database import Session, DBSession, get_db
from app.models import Teacher, SubjectClass, PermissionResp, PermissionBoard, NoticeResponse

router = APIRouter()

@router.get("/teacher/dashboard", response_model=TeacherDashboardResponse)
async def teacher_dash(current_teacher: Teacher = Depends(get_current_teacher)):

    return {
        "teacher_name": current_teacher.full_name,

        "assignments":[
            {
                "subject_class_id": assignment.id,
                "class_name":assignment.classroom.class_name,
                "subject_name":assignment.subject.subject_name
            }

            for assignment in current_teacher.assignments
        ],
        "parent_actions": []
    }

@router.get(
    "/teacher/dashboard/actions",
    response_model=list[ParentAction]
)
async def get_parent_actions(
    current_teacher=Depends(get_current_teacher),
    db: DBSession=Depends(get_db)
):

    responses = (
        db.query(PermissionResp)
        .join(
            PermissionBoard,
            PermissionResp.slip == PermissionBoard.id
        )
        .filter(
            PermissionBoard.teacher_id == current_teacher.id,
            PermissionResp.seen_at.is_(None)
        )
        .all()
    )

    actions = []

    for response in responses:

        actions.append(
            ParentAction(
                id=response.id,
                student_name=response.slip_obj.student.full_name,
                content=response.slip_obj.content,
                response=response.response,
                created_at=response.responded_at
            )
        )

    actions.sort(
        key=lambda x: x.created_at,
        reverse=True
    )

    return actions