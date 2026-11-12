from datetime import datetime
from io import BytesIO
from typing import List

import qrcode
from fastapi import APIRouter, Depends, Response

from app.database import DBSession, get_db
from app.auth.jwt_handler import get_current_student
from app.schemas import StudentDashboardResp, StudentPurchaseResp
from app.models import Student, Payment

router = APIRouter()


@router.get("/student/dashboard", response_model=StudentDashboardResp)
async def student_page(current_student: Student = Depends(get_current_student)):
    return {
        "student_name": current_student.full_name,

        "tokens": current_student.tokens,

        "subjects":[
            {
                "subject_class_id": subject_class.id,
                "subject_name": subject_class.subject.subject_name
            }
            for subject_class in current_student.classroom.subjects
        ]
    }


@router.get("/student/qr")
def student_qr(
    download: bool = False,
    current_student: Student = Depends(get_current_student)
):
    # permanent identity: rendered from the stored token, never regenerated
    image = qrcode.make(current_student.qr_token)

    buffer = BytesIO()
    image.save(buffer, format="PNG")

    headers = {
        "Cache-Control": "private, max-age=300"
    }

    if download:
        headers["Content-Disposition"] = (
            f'attachment; filename="brightloop-student-{current_student.id}-qr.png"'
        )

    return Response(
        content=buffer.getvalue(),
        media_type="image/png",
        headers=headers
    )


@router.get("/student/purchases", response_model=List[StudentPurchaseResp])
def student_purchases(
    db: DBSession = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    now = datetime.utcnow()

    payments = (
        db.query(Payment)
        .filter(Payment.student_id == current_student.id)
        .order_by(Payment.created_at.desc(), Payment.id.desc())
        .all()
    )

    changed = False
    history = []

    for payment in payments:

        # lazy expiry: never leave stale PROCESSING tickets on screen
        if payment.status == "PROCESSING" and now >= payment.expires_at:

            payment.status = "FAILED"
            changed = True

        history.append(
            StudentPurchaseResp(
                payment_id=payment.payment_id,
                amount=payment.amount,
                tokens=payment.amount,
                status=payment.status,
                created_at=payment.created_at,
                completed_at=payment.completed_at,
                cancelled_at=payment.cancelled_at
            )
        )

    if changed:
        db.commit()

    return history
