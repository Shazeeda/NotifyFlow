from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from models import NotificationRequest
from notification_service import generate_notification
from database import get_db
from db_models import Notification

app = FastAPI(title="NotifyFlow API")


@app.get("/")
def root():
    return {
        "message": "Welcome to NotifyFlow",
        "version": "2.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/notifications")
def create_notification(
    request: NotificationRequest,
    db: Session = Depends(get_db)
):
    message = generate_notification(request.event_type)

    if message is None:
        raise HTTPException(
            status_code=400,
            detail="Unsupported event type"
        )

    notification = Notification(
        customer_id=request.customer_id,
        email=request.email,
        event_type=request.event_type,
        message=message
    )

    db.add(notification)
    db.commit()
    db.refresh(notification)

    return {
        "notification_id": notification.id,
        "status": "accepted",
        "customer_id": request.customer_id,
        "email": request.email,
        "event_type": request.event_type,
        "message": message
    }


@app.get("/notifications")
def get_notifications(db: Session = Depends(get_db)):
    statement = (
        select(Notification)
        .order_by(Notification.id.desc())
        .limit(100)
    )

    notifications = db.scalars(statement).all()

    return notifications