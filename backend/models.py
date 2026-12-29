from pydantic import BaseModel, EmailStr, Field

class NotificationRequest(BaseModel):
    customer_id: str = Field(min_length=1)
    email: EmailStr
    event_type: str = Field(min_length=1)