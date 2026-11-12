import re
from datetime import date, timedelta, datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError

from app.auth.jwt_handler import get_current_canteen_admin
from app.database import DBSession, get_db
from app.models import (
    CanteenAdmin,
    CanteenItem,
    CanteenSession,
    CanteenWeeklySchedule,
    CanteenWindow,
    CanteenWindowItem,
)
from app.schemas import (
    CanteenItemCreate,
    CanteenItemResp,
    CanteenItemUpdate,
    CanteenWindowCreate,
    CanteenWindowResp,
    CanteenWindowUpdate,
    WeeklyDayIn,
    WeeklyScheduleIn,
    WindowMenuIn,
)

router = APIRouter()

TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


# ==========================================
# VALIDATION HELPERS
# ==========================================

def validate_time(value: str, field: str = "time"):
    if not TIME_RE.match(value or ""):
        raise HTTPException(
            status_code=400,
            detail=f"{field} must be in HH:MM format."
        )


def validate_time_range(opening_time: str, closing_time: str):
    validate_time(opening_time, "Opening time")
    validate_time(closing_time, "Closing time")
    if opening_time >= closing_time:
        raise HTTPException(
            status_code=400,
            detail="Closing time must be after opening time."
        )


def get_owned_item(
    db: DBSession,
    item_id: int,
    canteen_admin_id: int
) -> CanteenItem:
    item = (
        db.query(CanteenItem)
        .filter(
            CanteenItem.id == item_id,
            CanteenItem.canteen_admin_id == canteen_admin_id
        )
        .first()
    )

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Item not found."
        )

    return item


def get_owned_window(
    db: DBSession,
    window_id: int,
    canteen_admin_id: int
) -> CanteenWindow:
    window = (
        db.query(CanteenWindow)
        .filter(
            CanteenWindow.id == window_id,
            CanteenWindow.canteen_admin_id == canteen_admin_id
        )
        .first()
    )

    if not window:
        raise HTTPException(
            status_code=404,
            detail="Window not found."
        )

    return window


def window_resp(window: CanteenWindow) -> dict:
    return {
        "id": window.id,
        "window_date": window.window_date,
        "opening_time": window.opening_time,
        "closing_time": window.closing_time,
        "status": window.status,
        "created_at": window.created_at,
        "item_count": len(window.menu_items),
        "session_id": window.session.id if window.session else None
    }


def item_resp(item: CanteenItem) -> dict:
    return {
        "id": item.id,
        "name": item.name,
        "price": item.price,
        "type": item.type,
        "is_available": item.is_available,
        "created_at": item.created_at
    }


# ==========================================
# ITEMS
# ==========================================

@router.get("/canteen/items", response_model=list[CanteenItemResp])
async def list_items(
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    items = (
        db.query(CanteenItem)
        .filter(CanteenItem.canteen_admin_id == current_canteen_admin.id)
        .order_by(CanteenItem.id)
        .all()
    )

    return [item_resp(item) for item in items]


@router.post("/canteen/items", response_model=CanteenItemResp, status_code=201)
async def create_item(
    data: CanteenItemCreate,
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    name = data.name.strip()

    if not name:
        raise HTTPException(
            status_code=400,
            detail="Item name is required."
        )

    if data.price < 0:
        raise HTTPException(
            status_code=400,
            detail="Price cannot be negative."
        )

    if not data.type.strip():
        raise HTTPException(
            status_code=400,
            detail="Item type is required."
        )

    item = CanteenItem(
        canteen_admin_id=current_canteen_admin.id,
        name=name,
        price=data.price,
        type=data.type.strip(),
        is_available=data.is_available
    )

    db.add(item)
    db.commit()
    db.refresh(item)

    return item_resp(item)


@router.put("/canteen/items/{item_id}", response_model=CanteenItemResp)
async def update_item(
    item_id: int,
    data: CanteenItemUpdate,
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    item = get_owned_item(db, item_id, current_canteen_admin.id)

    name = data.name.strip()

    if not name:
        raise HTTPException(
            status_code=400,
            detail="Item name is required."
        )

    if data.price < 0:
        raise HTTPException(
            status_code=400,
            detail="Price cannot be negative."
        )

    if not data.type.strip():
        raise HTTPException(
            status_code=400,
            detail="Item type is required."
        )

    item.name = name
    item.price = data.price
    item.type = data.type.strip()
    item.is_available = data.is_available

    db.commit()
    db.refresh(item)

    return item_resp(item)


# ==========================================
# WEEKLY SCHEDULE
# ==========================================

DEFAULT_SCHEDULE = {
    0: (True, "11:00", "14:00"),
    1: (True, "10:30", "13:30"),
    2: (True, "11:00", "14:00"),
    3: (True, "11:00", "14:00"),
    4: (True, "10:00", "13:00"),
    5: (False, "11:00", "14:00"),
    6: (False, "11:00", "14:00"),
}


@router.get("/canteen/schedule")
async def get_schedule(
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    rows = (
        db.query(CanteenWeeklySchedule)
        .filter(CanteenWeeklySchedule.canteen_admin_id == current_canteen_admin.id)
        .all()
    )

    by_day = {row.day_of_week: row for row in rows}
    schedule = []

    for day in range(7):
        row = by_day.get(day)

        if row:
            schedule.append({
                "day_of_week": day,
                "is_enabled": row.is_enabled,
                "opening_time": row.opening_time,
                "closing_time": row.closing_time
            })
        else:
            enabled, opening, closing = DEFAULT_SCHEDULE[day]
            schedule.append({
                "day_of_week": day,
                "is_enabled": enabled,
                "opening_time": opening,
                "closing_time": closing
            })

    return schedule


@router.put("/canteen/schedule")
async def save_schedule(
    data: WeeklyScheduleIn,
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    days_seen = set()

    for day in data.days:

        if day.day_of_week < 0 or day.day_of_week > 6:
            raise HTTPException(
                status_code=400,
                detail="day_of_week must be between 0 and 6."
            )

        if day.day_of_week in days_seen:
            raise HTTPException(
                status_code=400,
                detail="Each weekday can only appear once."
            )

        days_seen.add(day.day_of_week)

        validate_time_range(day.opening_time, day.closing_time)

    if len(days_seen) != 7:
        raise HTTPException(
            status_code=400,
            detail="Schedule must contain all 7 weekdays."
        )

    existing = (
        db.query(CanteenWeeklySchedule)
        .filter(CanteenWeeklySchedule.canteen_admin_id == current_canteen_admin.id)
        .all()
    )

    by_day = {row.day_of_week: row for row in existing}

    for day in data.days:
        row = by_day.get(day.day_of_week)

        if row:
            row.is_enabled = day.is_enabled
            row.opening_time = day.opening_time
            row.closing_time = day.closing_time
        else:
            db.add(
                CanteenWeeklySchedule(
                    canteen_admin_id=current_canteen_admin.id,
                    day_of_week=day.day_of_week,
                    is_enabled=day.is_enabled,
                    opening_time=day.opening_time,
                    closing_time=day.closing_time
                )
            )

    db.commit()

    return {"message": "Weekly schedule saved."}


# ==========================================
# WINDOWS
# ==========================================

@router.get("/canteen/windows", response_model=list[CanteenWindowResp])
async def list_windows(
    scope: str = Query("all", pattern="^(all|upcoming|past)$"),
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    query = (
        db.query(CanteenWindow)
        .filter(CanteenWindow.canteen_admin_id == current_canteen_admin.id)
    )

    today = date.today()

    if scope == "upcoming":
        query = query.filter(CanteenWindow.window_date >= today)
    elif scope == "past":
        query = query.filter(CanteenWindow.window_date < today)

    windows = (
        query.order_by(
            CanteenWindow.window_date,
            CanteenWindow.opening_time
        ).all()
        if scope != "past"
        else query.order_by(
            CanteenWindow.window_date.desc(),
            CanteenWindow.opening_time.desc()
        ).all()
    )

    return [window_resp(window) for window in windows]


@router.post("/canteen/windows", response_model=CanteenWindowResp, status_code=201)
async def create_window(
    data: CanteenWindowCreate,
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    validate_time_range(data.opening_time, data.closing_time)

    if data.window_date < date.today():
        raise HTTPException(
            status_code=400,
            detail="Window date cannot be in the past."
        )

    existing = (
        db.query(CanteenWindow)
        .filter(
            CanteenWindow.canteen_admin_id == current_canteen_admin.id,
            CanteenWindow.window_date == data.window_date,
            CanteenWindow.opening_time == data.opening_time,
            CanteenWindow.closing_time == data.closing_time
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="A window already exists for this date and time period."
        )

    window = CanteenWindow(
        canteen_admin_id=current_canteen_admin.id,
        window_date=data.window_date,
        opening_time=data.opening_time,
        closing_time=data.closing_time,
        status="scheduled"
    )

    db.add(window)
    db.commit()
    db.refresh(window)

    return window_resp(window)


@router.put("/canteen/windows/{window_id}", response_model=CanteenWindowResp)
async def update_window(
    window_id: int,
    data: CanteenWindowUpdate,
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    window = get_owned_window(db, window_id, current_canteen_admin.id)

    if window.status != "scheduled":
        raise HTTPException(
            status_code=400,
            detail="Only scheduled windows can be edited."
        )

    validate_time_range(data.opening_time, data.closing_time)

    if data.window_date < date.today():
        raise HTTPException(
            status_code=400,
            detail="Window date cannot be in the past."
        )

    duplicate = (
        db.query(CanteenWindow)
        .filter(
            CanteenWindow.canteen_admin_id == current_canteen_admin.id,
            CanteenWindow.window_date == data.window_date,
            CanteenWindow.opening_time == data.opening_time,
            CanteenWindow.closing_time == data.closing_time,
            CanteenWindow.id != window.id
        )
        .first()
    )

    if duplicate:
        raise HTTPException(
            status_code=400,
            detail="A window already exists for this date and time period."
        )

    window.window_date = data.window_date
    window.opening_time = data.opening_time
    window.closing_time = data.closing_time

    db.commit()
    db.refresh(window)

    return window_resp(window)


@router.get("/canteen/windows/{window_id}")
async def get_window(
    window_id: int,
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    window = get_owned_window(db, window_id, current_canteen_admin.id)

    return {
        **window_resp(window),
        "menu_items": [
            {
                "item_id": entry.item_id,
                "item_name": entry.item_name,
                "selling_price": entry.selling_price,
                "is_available": entry.item.is_available if entry.item else None,
                "default_price": entry.item.price if entry.item else None
            }
            for entry in window.menu_items
        ]
    }


@router.put("/canteen/windows/{window_id}/menu")
async def set_window_menu(
    window_id: int,
    data: WindowMenuIn,
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    window = get_owned_window(db, window_id, current_canteen_admin.id)

    if window.status != "scheduled":
        raise HTTPException(
            status_code=400,
            detail="Menu can only be edited while the window is scheduled."
        )

    seen = set()

    for entry in data.items:

        if entry.item_id in seen:
            raise HTTPException(
                status_code=400,
                detail="An item can only appear once in a window."
            )

        seen.add(entry.item_id)

        if entry.selling_price < 0:
            raise HTTPException(
                status_code=400,
                detail="Selling price cannot be negative."
            )

    items_by_id = {}

    if data.items:
        rows = (
            db.query(CanteenItem)
            .filter(
                CanteenItem.id.in_([entry.item_id for entry in data.items]),
                CanteenItem.canteen_admin_id == current_canteen_admin.id
            )
            .all()
        )

        items_by_id = {row.id: row for row in rows}

        missing = [
            entry.item_id
            for entry in data.items
            if entry.item_id not in items_by_id
        ]

        if missing:
            raise HTTPException(
                status_code=404,
                detail=f"Items not found: {', '.join(str(i) for i in missing)}."
            )

    # replace the window's menu, snapshotting item names
    for row in list(window.menu_items):
        db.delete(row)

    db.flush()

    for entry in data.items:
        item = items_by_id[entry.item_id]
        db.add(
            CanteenWindowItem(
                window_id=window.id,
                item_id=item.id,
                selling_price=entry.selling_price,
                item_name=item.name
            )
        )

    db.commit()

    return {
        "message": "Window menu updated.",
        "item_count": len(data.items)
    }


@router.post("/canteen/windows/generate")
async def generate_windows(
    days: int = 7,
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    if days < 1 or days > 31:
        raise HTTPException(
            status_code=400,
            detail="days must be between 1 and 31."
        )

    schedule_rows = (
        db.query(CanteenWeeklySchedule)
        .filter(CanteenWeeklySchedule.canteen_admin_id == current_canteen_admin.id)
        .all()
    )

    schedule_by_day = {
        row.day_of_week: row
        for row in schedule_rows
        if row.is_enabled
    }

    created = []
    skipped = []
    today = date.today()

    for offset in range(days):
        target = today + timedelta(days=offset)
        schedule = schedule_by_day.get(target.weekday())

        if not schedule:
            continue

        existing = (
            db.query(CanteenWindow)
            .filter(
                CanteenWindow.canteen_admin_id == current_canteen_admin.id,
                CanteenWindow.window_date == target,
                CanteenWindow.opening_time == schedule.opening_time,
                CanteenWindow.closing_time == schedule.closing_time
            )
            .first()
        )

        if existing:
            skipped.append(target.isoformat())
            continue

        db.add(
            CanteenWindow(
                canteen_admin_id=current_canteen_admin.id,
                window_date=target,
                opening_time=schedule.opening_time,
                closing_time=schedule.closing_time,
                status="scheduled"
            )
        )

        created.append(target.isoformat())

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not generate windows due to duplicate entries."
        )

    return {
        "message": f"Created {len(created)} window(s), skipped {len(skipped)} existing.",
        "created": created,
        "skipped": skipped
    }


@router.post("/canteen/windows/{window_id}/start")
async def start_window(
    window_id: int,
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    window = get_owned_window(db, window_id, current_canteen_admin.id)

    if window.status == "open":
        raise HTTPException(
            status_code=400,
            detail="This window is already open."
        )

    if window.status == "closed":
        raise HTTPException(
            status_code=400,
            detail="This window is already closed."
        )

    if not window.menu_items:
        raise HTTPException(
            status_code=400,
            detail="Select at least one menu item before starting the window."
        )

    window.status = "open"

    session = CanteenSession(
        window_id=window.id,
        canteen_admin_id=current_canteen_admin.id,
        status="open"
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    return {
        "message": "Window started.",
        "window_id": window.id,
        "status": window.status,
        "session_id": session.id
    }


@router.post("/canteen/windows/{window_id}/close")
async def close_window(
    window_id: int,
    current_canteen_admin: CanteenAdmin = Depends(get_current_canteen_admin),
    db: DBSession = Depends(get_db)
):
    window = get_owned_window(db, window_id, current_canteen_admin.id)

    if window.status == "closed":
        raise HTTPException(
            status_code=400,
            detail="This window is already closed."
        )

    if window.status != "open":
        raise HTTPException(
            status_code=400,
            detail="Only an open window can be closed."
        )

    window.status = "closed"

    session = (
        db.query(CanteenSession)
        .filter(
            CanteenSession.window_id == window.id,
            CanteenSession.status == "open"
        )
        .first()
    )

    session_closed = False

    if session:
        session.status = "closed"
        session.ended_at = datetime.utcnow()
        session_closed = True

    db.commit()

    return {
        "message": "Window closed.",
        "window_id": window.id,
        "status": window.status,
        "session_id": session.id if session else None,
        "session_closed": session_closed
    }
