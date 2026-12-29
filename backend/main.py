from fastapi import FastAPI, HTTPException
from models import NotificationRequest
from notification_service import generate_notification

app = FastAPI(title="NotifyFlow API")

@app.get("/")
def root():
    return {
        "message": "Welcome to NotifyFlow",
        "version": "2.0"
    }

@app.post("/notifications")
def create_notification(request: NotificationRequest):
    message = generate_notification(request.event_type)

    if message is None:
        raise HTTPException(
            status_code=400,
            detail="Unsupported event type"
        )

    return {
        "status": "accepted",
        "customer_id": request.customer_id,
        "email": request.email,
        "event_type": request.event_type,
        "message": message
    }