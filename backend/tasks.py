from celery_app import celery_app
from database import SessionLocal
from db_models import Notification


@celery_app.task
def test_worker():
    return "NotifyFlow worker is running!"


@celery_app.task
def process_notification(notification_id: int):
    with SessionLocal() as db:
        notification = db.get(Notification, notification_id)

        if notification is None:
            raise ValueError("Notification not found")

        notification.status = "processed"

        db.commit()

        return f"Notification {notification_id} processed successfully"