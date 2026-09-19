from fastapi import APIRouter, Depends, HTTPException
from app.database import DBSession, get_db
from app.models import Parent, Student, ParentStudent, PermissionResp, NoticeBoard, NoticeResponse, SubjectClass, Assignment, Classes, PermissionBoard
from app.auth.jwt_handler import get_current_parent, get_current_student
from app.schemas import ParentDashboardResp, ParentChildResp, ClassesSchema, Attentions, Children

router = APIRouter()

@router.get(
    "/parent/dashboard",
    response_model=ParentDashboardResp
)
async def get_parent(
    current_parent: Parent = Depends(get_current_parent),
    db: DBSession = Depends(get_db)
):

    # -----------------------------------
    # GET CHILDREN
    # -----------------------------------

    parent_students = (
        db.query(ParentStudent)
        .filter(
            ParentStudent.parent_id == current_parent.id
        )
        .all()
    )

    child_data = []

    attention_data = []

    classes_data = []

    # -----------------------------------
    # PROCESS EACH CHILD
    # -----------------------------------

    for relation in parent_students:

        student = (
            db.query(Student)
            .filter(
                Student.id == relation.student_id
            )
            .first()
        )

        if not student:
            continue


        # -------------------------------
        # CHILD
        # -------------------------------

        child_data.append(
            Children(
                id=student.id,
                name=student.full_name,
                class_name=student.classroom.class_name
            )
        )


        # -------------------------------
        # CLASS
        # -------------------------------

        clas = (
            db.query(Classes)
            .filter(
                Classes.id == student.class_id
            )
            .first()
        )

        if clas:

            subjects = (
                db.query(SubjectClass)
                .filter(
                    SubjectClass.class_id == clas.id
                )
                .all()
            )

            classes_data.append(
                ClassesSchema(
                    id=clas.id,
                    class_name=clas.class_name,
                    subject_count=len(subjects)
                )
            )


        # =================================
        # PERMISSION SLIPS
        # =================================

        permission_slips = (
            db.query(PermissionBoard)
            .filter(
                PermissionBoard.target_stud == student.id
            )
            .all()
        )

        for slip in permission_slips:

            response = (
                db.query(PermissionResp)
                .filter(
                    PermissionResp.slip == slip.id
                )
                .first()
            )

            # No response yet
            if not response:

                attention_data.append(
                    Attentions(
                        id=slip.id,
                        child_id=student.id,
                        type="permission",
                        title="Permission Slip",
                        description=slip.content,
                        created_at=slip.created_at,
                        due_label=(
                            slip.expiry.strftime("%d %b")
                            if slip.expiry
                            else None
                        ),
                        urgent=False
                    )
                )


        # =================================
        # NOTICES
        # =================================

        notices = (
            db.query(NoticeBoard)
            .filter(
                NoticeBoard.target_student == student.id
            )
            .all()
        )

        for notice in notices:

            response = (
                db.query(NoticeResponse)
                .filter(
                    NoticeResponse.notice_id == notice.id
                )
                .first()
            )

            # Parent hasn't responded
            if not response:

                attention_data.append(
                    Attentions(
                        id=notice.id,
                        child_id=student.id,
                        type="notice",
                        title="School Notice",
                        description=notice.content,
                        created_at=notice.published_at,
                        due_label=None,
                        urgent=False
                    )
                )


        # =================================
        # ASSIGNMENTS
        # =================================

        assignments = (
            db.query(Assignment)
            .filter(
                Assignment.student_id == student.id,
                Assignment.status == "pending"
            )
            .all()
        )

        for assignment in assignments:

            attention_data.append(
                Attentions(
                    id=assignment.id,
                    child_id=student.id,
                    type="assignment",
                    title="Pending Assignment",
                    description="You have an assignment waiting.",
                    created_at=assignment.assigned_at,
                    due_label=None,
                    urgent=False
                )
            )


    # -----------------------------------
    # SORT ATTENTION
    # -----------------------------------

    attention_data.sort(
        key=lambda x: x.created_at,
        reverse=True
    )


    # -----------------------------------
    # REMOVE DUPLICATE CLASSES
    # -----------------------------------

    unique_classes = {}

    for clas in classes_data:
        unique_classes[clas.id] = clas

    classes_data = list(unique_classes.values())


    # -----------------------------------
    # RESPONSE
    # -----------------------------------

    return ParentDashboardResp(
        parent_name=current_parent.full_name,
        child=child_data,
        attention=attention_data,
        classes=classes_data
    )

@router.get("/parent/children", response_model=ParentChildResp)
async def child_select(
    current_parent: Parent = Depends(get_current_parent)
):
    
    return {
        "parent_name": current_parent.full_name,

        "children":[
            {
                "student_id": link.student.id,
                "full_name": link.student.full_name,
                "roll_no": link.student.roll_no
            }
            for link in current_parent.children
        ]
    }

@router.get("/parent/subjects/{student_id}")
async def student_page(
    student_id: int,
    current_parent: Student = Depends(get_current_parent),
    db: DBSession = Depends(get_db)
):
    link = (
        db.query(ParentStudent)
        .filter(
            ParentStudent.parent_id == current_parent.id,
            ParentStudent.student_id == student_id
        )
        .first()
    )
    if not link:
        raise HTTPException(
            status_code=403,
            detail="you cant access this student"
        )

    student = (
        db.query(Student)
        .filter(Student.id==student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="student not found"
        )

    return {
        "student_name":student.full_name,

        "subjects":[
            {
                "subject_class_id": subject_class.id,
                "subject_name": subject_class.subject.subject_name
            }
            for subject_class in student.classroom.subjects
        ]
    }

#@router.get("/parent/{child_id}/analytics")
