from fastapi import FastAPI
from models import NotificationRequest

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
def create_notification(request: NotificationRequest):
    return {
        "status": "accepted",
        "customer_id": request.customer_id,
        "email": request.email,
        "event_type": request.event_type
    }