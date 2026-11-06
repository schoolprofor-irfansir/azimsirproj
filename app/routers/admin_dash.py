from fastapi import APIRouter, Depends, HTTPException
from passlib.context import CryptContext
from app.auth.jwt_handler import get_current_admin
from app.database import DBSession, get_db
from app.models import Admin, Teacher, Student, Parent, CanteenAdmin, Users
from app.schemas import CanteenAdminCreate

router = APIRouter()

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

def username_taken(db: DBSession, username: str) -> bool:
    checks = [
        db.query(Admin).filter(Admin.name == username).first(),
        db.query(Teacher).filter(Teacher.username == username).first(),
        db.query(Student).filter(Student.username == username).first(),
        db.query(Parent).filter(Parent.username == username).first(),
        db.query(CanteenAdmin).filter(CanteenAdmin.username == username).first(),
    ]
    return any(checks)

def get_admin_user_id(db: DBSession, admin: Admin) -> int:
    # admins and their Users rows are created in the same order by create_admin.py,
    # so the k-th Admin (by id) pairs with the k-th Users(role="ADMIN") row (by id).
    admins = db.query(Admin).order_by(Admin.id).all()
    admin_users = (
        db.query(Users)
        .filter(Users.role == "ADMIN")
        .order_by(Users.id)
        .all()
    )
    index = next(
        (i for i, a in enumerate(admins) if a.id == admin.id),
        None
    )
    if index is not None and index < len(admin_users):
        return admin_users[index].id

    user = Users(role="ADMIN")
    db.add(user)
    db.flush()
    return user.id

@router.get("/admin/dashboard")
async def admin_dashboard(
    current_admin: Admin = Depends(get_current_admin)
):
    return {
        "admin_name": current_admin.name
    }

@router.post("/admin/canteen-admins")
async def create_canteen_admin(
    data: CanteenAdminCreate,
    current_admin: Admin = Depends(get_current_admin),
    db: DBSession = Depends(get_db)
):
    username = data.username.strip()
    password = data.password

    if not username:
        raise HTTPException(
            status_code=400,
            detail="Username is required."
        )

    if len(password) < 8:
        raise HTTPException(
            status_code=400,
            detail="Password must be at least 8 characters long."
        )

    if username_taken(db, username):
        raise HTTPException(
            status_code=400,
            detail="Username is already taken."
        )

    canteen_admin = CanteenAdmin(
        username=username,
        hashed_pass=pwd_context.hash(password)
    )

    db.add(canteen_admin)
    db.flush()

    creator_user_id = get_admin_user_id(
        db,
        current_admin
    )

    user = Users(
        role="CANTEEN_ADMIN",
        canteen_admin_id=canteen_admin.id,
        admin_id=creator_user_id
    )

    db.add(user)
    db.commit()

    return {
        "message": "Canteen admin created successfully",
        "username": username
    }