from pydantic import BaseModel

class NotificationRequest(BaseModel):
    customer_id: str
    email: str
    event_type: str