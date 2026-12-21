"""Celery worker: lambe kaam (video generation, FFmpeg) background mein chalenge."""
from celery import Celery
from app.core.config import get_settings

settings = get_settings()
celery_app = Celery("ai_video_studio", broker=settings.celery_broker_url, backend=settings.celery_result_backend)
celery_app.conf.task_serializer = "json"
celery_app.conf.result_serializer = "json"
celery_app.conf.accept_content = ["json"]


@celery_app.task(name="ping")
def ping() -> str:
    return "pong"
