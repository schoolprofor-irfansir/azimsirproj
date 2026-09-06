from app.models import Notification

def create_notification(
        db,
        user_id: int,
        passed_title: str,
        passed_message: str,
        passed_type: str
):
    notification = Notification(
        recipient_id = user_id,
        title = passed_title,
        message = passed_message, 
        type = passed_type
    )

    db.add(notification)