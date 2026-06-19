import os
from celery import Celery

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "travel_tasks",
    broker=REDIS_URL,
    backend=REDIS_URL
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

celery_app.conf.beat_schedule = {
    "refresh-weather-every-30-seconds-for-testing": {
        "task": "celery_tasks.refresh_all_tasks_weather",
        "schedule": 30.0,
    }
}

celery_app.autodiscover_tasks(["celery_tasks"], force=True)