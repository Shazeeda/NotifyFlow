from sqlalchemy import Column, Integer, String, Text, DateTime, func
from database import Base


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True)
    customer_id = Column(String, nullable=False)
    email = Column(String, nullable=False)
    event_type = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String, server_default="generated", nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())