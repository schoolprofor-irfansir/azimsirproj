from fastapi import APIRouter, Depends
from app.auth.jwt_handler import get_current_admin
from app.models import Admin

router = APIRouter()

@router.get("/admin/dashboard")
async def admin_dashboard(
    current_admin: Admin = Depends(get_current_admin)
):
    return {
        "admin_name": current_admin.name
    }