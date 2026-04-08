from celery import Celery
from ..config import settings

celery_app = Celery("storyshorts", broker=settings.REDIS_URL, backend=settings.REDIS_URL)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    imports=["app.workers.tasks"],
    task_always_eager=True,
    task_eager_propagates=True
)

# Export celery_app
__all__ = ["celery_app"]
