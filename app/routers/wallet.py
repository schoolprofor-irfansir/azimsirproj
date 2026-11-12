import re
import secrets
from datetime import datetime, timedelta
from io import BytesIO

import qrcode
from qrcode.image.svg import SvgImage
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func

from app.auth.jwt_handler import get_current_canteen_admin, get_current_parent
from app.database import DBSession, get_db
from app.models import (
    CanteenAdmin,
    Parent,
    ParentStudent,
    Student,
    Payment,
)
from app.schemas import (
    PaymentCreate,
    PaymentDetailResp,
    PaymentHistoryResp,
)

router = APIRouter()

EXPIRY_SECONDS = 120
ORIGIN_RE = re.compile(r"^https?://[^/\s]+$")


def utcnow() -> datetime:
    return datetime.utcnow()


def expire_if_needed(db: DBSession, payment: Payment) -> bool:
    """Mark a stale PROCESSING payment FAILED. Returns True when it expired."""
    if payment.status == "PROCESSING" and utcnow() >= payment.expires_at:
        payment.status = "FAILED"
        db.commit()
        return True

    return False


def get_owned_payment(
    db: DBSession,
    payment_id: str,
    parent_id: int
) -> Payment:
    payment = (
        db.query(Payment)
        .filter(
            Payment.payment_id == payment_id,
            Payment.parent_id == parent_id
        )
        .first()
    )

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found."
        )

    return payment


def payment_detail(payment: Payment, student_name: str) -> dict:
    remaining = 0

    if payment.status == "PROCESSING":
        remaining = max(
            0,
            int((payment.expires_at - utcnow()).total_seconds())
        )

    return {
        "payment_id": payment.payment_id,
        "student_id": payment.student_id,
        "student_name": student_name,
        "amount": payment.amount,
        "tokens": payment.amount,
        "status": payment.status,
        "created_at": payment.created_at,
        "expires_at": payment.expires_at,
        "completed_at": payment.completed_at,
        "cancelled_at": payment.cancelled_at,
        "seconds_remaining": remaining
    }


def render_qr_svg(target_url: str) -> str:
    image = qrcode.make(
        target_url,
        image_factory=SvgImage,
        box_size=20,
        border=1
    )

    buffer = BytesIO()
    image.save(buffer)

    return buffer.getvalue().decode("utf-8")


# ==========================================
# PAYMENT TICKET CREATION (PARENT)
# ==========================================

@router.post("/parent/wallet/payments", status_code=201)
def create_payment(
    data: PaymentCreate,
    current_parent: Parent = Depends(get_current_parent),
    db: DBSession = Depends(get_db)
):
    if not ORIGIN_RE.match(data.origin):
        raise HTTPException(
            status_code=400,
            detail="Invalid origin."
        )

    # ownership: parent can only ticket their own children
    link = (
        db.query(ParentStudent)
        .filter(
            ParentStudent.parent_id == current_parent.id,
            ParentStudent.student_id == data.student_id
        )
        .first()
    )

    if not link:
        raise HTTPException(
            status_code=403,
            detail="You can only create tickets for your own children."
        )

    student = (
        db.query(Student)
        .filter(Student.id == data.student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found."
        )

    now = utcnow()

    payment = None

    for _ in range(3):
        candidate = f"PAY-{secrets.token_hex(6).upper()}"
        exists = (
            db.query(Payment.id)
            .filter(Payment.payment_id == candidate)
            .first()
        )

        if not exists:
            payment = Payment(
                payment_id=candidate,
                parent_id=current_parent.id,
                student_id=student.id,
                amount=data.amount,
                status="PROCESSING",
                created_at=now,
                expires_at=now + timedelta(seconds=EXPIRY_SECONDS)
            )
            db.add(payment)
            break

    if payment is None:
        raise HTTPException(
            status_code=500,
            detail="Could not generate a payment id. Please try again."
        )

    db.commit()
    db.refresh(payment)

    payment_url = (
        f"{data.origin}/static/wallet_pay.html"
        f"?payment_id={payment.payment_id}"
    )

    return {
        **payment_detail(payment, student.full_name),
        "qr_svg": render_qr_svg(payment_url)
    }


# ==========================================
# PAYMENT DETAIL (CONFIRMATION PAGE)
# ==========================================

@router.get("/parent/wallet/payments/{payment_id}", response_model=PaymentDetailResp)
def get_payment(
    payment_id: str,
    current_parent: Parent = Depends(get_current_parent),
    db: DBSession = Depends(get_db)
):
    payment = get_owned_payment(db, payment_id, current_parent.id)

    expire_if_needed(db, payment)

    student = (
        db.query(Student)
        .filter(Student.id == payment.student_id)
        .first()
    )

    return payment_detail(
        payment,
        student.full_name if student else "Unknown student"
    )


# ==========================================
# SHARED CONFIRM/CANCEL TRANSITION
# ==========================================

def transition_payment(
    db: DBSession,
    payment_id: str,
    parent_id: int,
    choice: str  # "yes" or "no"
) -> dict:
    # lock the payment row so concurrent requests serialize on it
    payment = (
        db.query(Payment)
        .filter(
            Payment.payment_id == payment_id,
            Payment.parent_id == parent_id
        )
        .with_for_update()
        .first()
    )

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found."
        )

    if payment.status == "PROCESSING" and utcnow() >= payment.expires_at:
        payment.status = "FAILED"
        db.commit()

    if payment.status != "PROCESSING":
        detail = {
            "COMPLETED": "This payment is already completed.",
            "CANCELLED": "This payment was cancelled.",
            "FAILED": "This payment expired and was cancelled."
        }.get(payment.status, "This payment is no longer pending.")

        raise HTTPException(
            status_code=400,
            detail=detail
        )

    now = utcnow()

    if choice == "yes":
        student = (
            db.query(Student)
            .filter(Student.id == payment.student_id)
            .with_for_update()
            .first()
        )

        student.tokens = (student.tokens or 0) + payment.amount

        payment.status = "COMPLETED"
        payment.completed_at = now

        db.commit()

        return {
            "message": "Payment completed. Tokens credited.",
            "status": payment.status,
            "payment_id": payment.payment_id,
            "credited_tokens": payment.amount,
            "new_balance": student.tokens
        }

    payment.status = "CANCELLED"
    payment.cancelled_at = now

    db.commit()

    return {
        "message": "Payment cancelled.",
        "status": payment.status,
        "payment_id": payment.payment_id
    }


@router.post("/parent/wallet/payments/{payment_id}/yes")
def confirm_payment(
    payment_id: str,
    current_parent: Parent = Depends(get_current_parent),
    db: DBSession = Depends(get_db)
):
    return transition_payment(
        db,
        payment_id,
        current_parent.id,
        "yes"
    )


@router.post("/parent/wallet/payments/{payment_id}/no")
def cancel_payment(
    payment_id: str,
    current_parent: Parent = Depends(get_current_parent),
    db: DBSession = Depends(get_db)
):
    return transition_payment(
        db,
        payment_id,
        current_parent.id,
        "no"
    )


# ==========================================
# CANTEEN ADMIN — WALLET OVERVIEW
# ==========================================

@router.get("/canteen/wallet/summary")
def wallet_summary(
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    total = (
        db.query(func.coalesce(func.sum(Payment.amount), 0))
        .filter(Payment.status == "COMPLETED")
        .scalar()
    )

    count = (
        db.query(func.count(Payment.id))
        .filter(Payment.status == "COMPLETED")
        .scalar()
    )

    return {
        "incoming_balance": int(total),
        "completed_transactions": int(count)
    }


@router.get("/canteen/wallet/transactions", response_model=list[PaymentHistoryResp])
def wallet_transactions(
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    rows = (
        db.query(Payment, Parent.full_name, Student.full_name)
        .join(Parent, Payment.parent_id == Parent.id)
        .join(Student, Payment.student_id == Student.id)
        .order_by(Payment.created_at.desc(), Payment.id.desc())
        .limit(500)
        .all()
    )

    return [
        {
            "payment_id": payment.payment_id,
            "parent_name": parent_name,
            "student_name": student_name,
            "amount": payment.amount,
            "tokens": payment.amount,
            "status": payment.status,
            "created_at": payment.created_at,
            "completed_at": payment.completed_at,
            "cancelled_at": payment.cancelled_at
        }
        for payment, parent_name, student_name in rows
    ]
