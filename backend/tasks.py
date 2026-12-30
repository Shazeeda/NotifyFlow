from celery_app import celery_app


@celery_app.task
def test_worker():
    return "NotifyFlow worker is running!"