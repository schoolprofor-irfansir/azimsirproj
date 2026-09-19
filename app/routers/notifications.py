from fastapi import APIRouter, HTTPException, Depends
from app.schemas import NotificationResp
from app.auth.jwt_handler import get_current_user
from app.database import DBSession, get_db
from app.models import Users, Notification, Parent

router = APIRouter()

@router.get("/notifications", response_model=list[NotificationResp])
async def get_notifications(
    current_user = Depends(get_current_user),
    db: DBSession = Depends(get_db)
):

    if isinstance(current_user, Parent):
        user = current_user.user_parent[0]

        notifications = (
            db.query(Notification)
            .filter(Notification.recipient_id == user.id)
            .all()
        )

        list_of_notifications_resp = []

        for notification in notifications:
            list_of_notifications_resp.append(
                NotificationResp(
                    id=notification.id,
                    title=notification.title,
                    message=notification.message,
                    type=notification.type,
                    created_at=notification.created_at,
                    is_read=notification.is_seen
                )
            )

        return list_of_notifications_resp

@router.post("/notifications/read-all")
async def mark_notifications_as_seen(
    current_user=Depends(get_current_user),
    db: DBSession = Depends(get_db)
):

    if not isinstance(current_user, Parent):
        raise HTTPException(
            status_code=403,
            detail="Parents only"
        )

    if not current_user.user_parent:
        raise HTTPException(
            status_code=404,
            detail="User account not found"
        )

    user = current_user.user_parent[0]

    updated = (
        db.query(Notification)
        .filter(
            Notification.recipient_id == user.id,
            Notification.is_seen == False
        )
        .update(
            {
                Notification.is_seen: True
            },
            synchronize_session=False
        )
    )

    db.commit()

    return {
        "message": "Notifications marked as seen",
        "updated": updated
    }