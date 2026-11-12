import secrets
from datetime import datetime

import cv2
import numpy as np
from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
)
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from app.auth.jwt_handler import get_current_canteen_admin
from app.database import DBSession, get_db
from app.models import (
    CanteenAdmin,
    CanteenSession,
    CanteenWindow,
    CanteenWindowItem,
    Purchase,
    PurchaseItem,
    Student,
)
from app.schemas import (
    CanteenCheckoutIn,
    CanteenIdentifiedStudentResp,
    CanteenOperationItemResp,
    CanteenOperationResp,
    CanteenPurchaseItemResp,
    CanteenPurchaseResp,
)

router = APIRouter()

MAX_QR_BYTES = 5 * 1024 * 1024

ALLOWED_IMAGE_TYPES = {
    "image/png",
    "image/jpeg",
    "image/jpg",
    "image/webp",
    "image/bmp",
    "image/gif",
}


# ==========================================
# LOOKUPS / LOCKS
# ==========================================

def get_owned_session(
    db: DBSession,
    session_id: int,
    canteen_admin_id: int,
    lock: bool = False
) -> CanteenSession:
    query = (
        db.query(CanteenSession)
        .filter(
            CanteenSession.id == session_id,
            CanteenSession.canteen_admin_id == canteen_admin_id
        )
    )

    if lock:
        query = query.with_for_update()

    session = query.first()

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Canteen session not found."
        )

    return session


def ensure_session_open(session: CanteenSession):
    if session.status != "open":
        raise HTTPException(
            status_code=400,
            detail="This canteen session is closed."
        )

    window = session.window

    if not window or window.status != "open":
        raise HTTPException(
            status_code=400,
            detail="This canteen window is no longer open."
        )


def lock_open_window(
    db: DBSession,
    session: CanteenSession
) -> CanteenWindow:
    window = (
        db.query(CanteenWindow)
        .filter(CanteenWindow.id == session.window_id)
        .with_for_update()
        .first()
    )

    if not window:
        raise HTTPException(
            status_code=404,
            detail="Canteen window not found."
        )

    if session.status != "open" or window.status != "open":
        raise HTTPException(
            status_code=400,
            detail="Purchases are only allowed while the window is open."
        )

    return window


# ==========================================
# QR IMAGE VALIDATION / DECODING
# ==========================================

def read_qr_upload(file: UploadFile) -> bytes:
    content_type = (file.content_type or "").lower()

    if content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Upload a PNG, JPEG, WEBP, BMP or GIF image."
        )

    data = file.file.read(MAX_QR_BYTES + 1)

    if not data:
        raise HTTPException(
            status_code=400,
            detail="The uploaded image is empty."
        )

    if len(data) > MAX_QR_BYTES:
        raise HTTPException(
            status_code=413,
            detail="The QR image must be 5 MB or smaller."
        )

    return data


def decode_qr_token(data: bytes) -> str:
    image = cv2.imdecode(
        np.frombuffer(data, dtype=np.uint8),
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a readable image."
        )

    value, _, _ = cv2.QRCodeDetector().detectAndDecode(image)

    value = (value or "").strip()

    if not value:
        raise HTTPException(
            status_code=400,
            detail="No QR code was found in the uploaded image."
        )

    return value


def find_student_by_qr(
    db: DBSession,
    token: str
) -> Student:
    student = (
        db.query(Student)
        .filter(Student.qr_token == token)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="This QR code does not belong to a BrightLoop student."
        )

    return student


# ==========================================
# CART / PRICING
# ==========================================

def build_cart(
    db: DBSession,
    window: CanteenWindow,
    payload: CanteenCheckoutIn
) -> tuple[list[dict], float]:
    menu_entries = (
        db.query(CanteenWindowItem)
        .options(joinedload(CanteenWindowItem.item))
        .filter(CanteenWindowItem.window_id == window.id)
        .all()
    )

    menu_by_id = {entry.id: entry for entry in menu_entries}

    seen = set()
    lines = []
    total = 0.0

    for row in payload.items:

        if row.window_item_id in seen:
            raise HTTPException(
                status_code=400,
                detail="An item can only appear once in the cart."
            )

        seen.add(row.window_item_id)

        entry = menu_by_id.get(row.window_item_id)

        if not entry:
            raise HTTPException(
                status_code=400,
                detail="A cart item is not part of this window."
            )

        if not entry.item or not entry.item.is_available:
            raise HTTPException(
                status_code=400,
                detail=f"{entry.item_name} is currently unavailable."
            )

        quantity = int(row.quantity)

        if quantity < 1 or quantity > 99:
            raise HTTPException(
                status_code=400,
                detail="Item quantities must be between 1 and 99."
            )

        unit_price = float(entry.selling_price)

        if unit_price < 0:
            raise HTTPException(
                status_code=400,
                detail="Selling price cannot be negative."
            )

        line_total = round(unit_price * quantity, 2)

        lines.append({
            "item_id": entry.item_id,
            "item_name": entry.item_name,
            "quantity": quantity,
            "unit_price": unit_price,
            "line_total": line_total
        })

        total += line_total

    if not lines:
        raise HTTPException(
            status_code=400,
            detail="The cart is empty."
        )

    return lines, round(total, 2)


def generate_purchase_id(db: DBSession) -> str:
    for _ in range(5):
        purchase_id = "PUR-" + secrets.token_hex(6).upper()

        exists = (
            db.query(Purchase.id)
            .filter(Purchase.purchase_id == purchase_id)
            .first()
        )

        if not exists:
            return purchase_id

    raise HTTPException(
        status_code=500,
        detail="Could not generate a purchase ID."
    )


def purchase_resp(purchase: Purchase) -> CanteenPurchaseResp:
    tokens_deducted = 0

    if (
        purchase.payment_method == "TOKENS"
        and purchase.balance_before is not None
        and purchase.balance_after is not None
    ):
        tokens_deducted = purchase.balance_before - purchase.balance_after

    student = purchase.student

    return CanteenPurchaseResp(
        purchase_id=purchase.purchase_id,
        payment_method=purchase.payment_method,
        total_amount=purchase.total_amount,
        status=purchase.status,
        created_at=purchase.created_at,
        completed_at=purchase.completed_at,
        student_name=student.full_name if student else None,
        student_roll_no=student.roll_no if student else None,
        balance_before=purchase.balance_before,
        balance_after=purchase.balance_after,
        tokens_deducted=tokens_deducted,
        items=[
            CanteenPurchaseItemResp(
                item_name=item.item_name,
                quantity=item.quantity,
                unit_price=item.unit_price,
                line_total=item.line_total
            )
            for item in purchase.items
        ]
    )


# ==========================================
# OPERATING PAGE DATA
# ==========================================

@router.get(
    "/canteen/sessions/{session_id}/operations",
    response_model=CanteenOperationResp
)
def get_operations(
    session_id: int,
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    session = get_owned_session(db, session_id, current_canteen_admin.id)

    window = session.window

    if not window:
        raise HTTPException(
            status_code=404,
            detail="Canteen window not found."
        )

    entries = (
        db.query(CanteenWindowItem)
        .options(joinedload(CanteenWindowItem.item))
        .filter(CanteenWindowItem.window_id == window.id)
        .order_by(CanteenWindowItem.item_name)
        .all()
    )

    return CanteenOperationResp(
        session_id=session.id,
        session_status=session.status,
        session_started_at=session.started_at,
        window_id=window.id,
        window_date=window.window_date,
        opening_time=window.opening_time,
        closing_time=window.closing_time,
        window_status=window.status,
        items=[
            CanteenOperationItemResp(
                window_item_id=entry.id,
                item_id=entry.item_id,
                item_name=entry.item_name,
                type=entry.item.type if entry.item else "",
                selling_price=entry.selling_price,
                is_available=bool(entry.item and entry.item.is_available)
            )
            for entry in entries
        ]
    )


# ==========================================
# STUDENT IDENTIFICATION (QR UPLOAD)
# ==========================================

@router.post(
    "/canteen/sessions/{session_id}/identify",
    response_model=CanteenIdentifiedStudentResp
)
def identify_student(
    session_id: int,
    file: UploadFile = File(...),
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    session = get_owned_session(db, session_id, current_canteen_admin.id)

    ensure_session_open(session)

    token = decode_qr_token(read_qr_upload(file))

    student = find_student_by_qr(db, token)

    classroom = student.classroom

    return CanteenIdentifiedStudentResp(
        student_id=student.id,
        student_name=student.full_name,
        roll_no=student.roll_no,
        class_name=classroom.class_name if classroom else None,
        tokens=student.tokens
    )


# ==========================================
# CHECKOUT
# ==========================================

@router.post(
    "/canteen/sessions/{session_id}/checkout",
    response_model=CanteenPurchaseResp
)
def checkout(
    session_id: int,
    payload: str = Form(...),
    file: UploadFile | None = File(None),
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    try:
        data = CanteenCheckoutIn.model_validate_json(payload)
    except ValidationError:
        raise HTTPException(
            status_code=400,
            detail="Invalid checkout details."
        )

    if data.payment_method == "CASH" and not data.cash_received:
        raise HTTPException(
            status_code=400,
            detail="Confirm that cash has been received before completing the purchase."
        )

    # lock the session, then the window: serialises checkouts for this session
    session = get_owned_session(
        db,
        session_id,
        current_canteen_admin.id,
        lock=True
    )

    window = lock_open_window(db, session)

    # idempotency: a repeated request returns the purchase it already created
    existing = (
        db.query(Purchase)
        .filter(Purchase.request_id == data.request_id)
        .first()
    )

    if existing:
        if (
            existing.canteen_admin_id != current_canteen_admin.id
            or existing.session_id != session.id
        ):
            raise HTTPException(
                status_code=409,
                detail="This checkout request was already used."
            )

        return purchase_resp(existing)

    lines, total = build_cart(db, window, data)

    student = None
    balance_before = None
    balance_after = None

    if data.payment_method == "TOKENS":

        if file is None:
            raise HTTPException(
                status_code=400,
                detail="Upload the student's QR code image."
            )

        token = decode_qr_token(read_qr_upload(file))

        identified = find_student_by_qr(db, token)

        # lock the student row before reading/deducting the trusted balance
        student = (
            db.query(Student)
            .filter(Student.id == identified.id)
            .with_for_update()
            .first()
        )

        if not student:
            raise HTTPException(
                status_code=404,
                detail="Student not found."
            )

        if abs(total - round(total)) > 1e-9:
            raise HTTPException(
                status_code=400,
                detail="Token totals must be a whole number. Adjust the cart or use cash."
            )

        token_total = int(round(total))

        if student.tokens < token_total:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Insufficient tokens: balance {student.tokens}, "
                    f"order total {token_total}."
                )
            )

        balance_before = student.tokens
        student.tokens = student.tokens - token_total
        balance_after = student.tokens

        total = float(token_total)

    purchase = Purchase(
        purchase_id=generate_purchase_id(db),
        request_id=data.request_id,
        student_id=student.id if student else None,
        canteen_admin_id=current_canteen_admin.id,
        window_id=window.id,
        session_id=session.id,
        payment_method=data.payment_method,
        total_amount=total,
        status="COMPLETED",
        balance_before=balance_before,
        balance_after=balance_after,
        created_at=datetime.utcnow(),
        completed_at=datetime.utcnow()
    )

    db.add(purchase)

    try:
        db.flush()

        for line in lines:
            db.add(
                PurchaseItem(
                    purchase_id=purchase.id,
                    item_id=line["item_id"],
                    item_name=line["item_name"],
                    quantity=line["quantity"],
                    unit_price=line["unit_price"],
                    line_total=line["line_total"]
                )
            )

        db.commit()

    except IntegrityError:
        db.rollback()

        existing = (
            db.query(Purchase)
            .filter(Purchase.request_id == data.request_id)
            .first()
        )

        if existing:
            return purchase_resp(existing)

        raise HTTPException(
            status_code=409,
            detail="Checkout could not be completed. Please try again."
        )

    return purchase_resp(purchase)
