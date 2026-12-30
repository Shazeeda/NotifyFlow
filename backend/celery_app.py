import os
from celery import Celery

CELERY_BROKER_URL = os.getenv(
    "CELERY_BROKER_URL",
    "redis://redis:6379/0"
)

celery_app = Celery(
    "notifyflow",
    broker=CELERY_BROKER_URL,
    include=["tasks"]
)