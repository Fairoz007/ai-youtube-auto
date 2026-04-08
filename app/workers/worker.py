from celery import Celery
from ..config import settings
from .tasks import render_video_task, generate_script_task, generate_voice_task, generate_subtitles_task, upload_to_youtube_task

celery_app = Celery("storyshorts", broker=settings.REDIS_URL, backend=settings.REDIS_URL)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True
)

# Export tasks
__all__ = ["celery_app", "render_video_task", "generate_script_task", "generate_voice_task", "generate_subtitles_task", "upload_to_youtube_task"]
