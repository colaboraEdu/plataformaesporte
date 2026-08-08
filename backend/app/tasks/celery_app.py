"""Celery application configuration."""

from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "betvision",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.tasks.ingestion",
        "app.tasks.predictions",
        "app.tasks.alerts",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="America/Sao_Paulo",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    beat_schedule={
        # Scheduled tasks to be added as modules are created
        # "ingest-odds-every-5-minutes": {
        #     "task": "app.tasks.ingestion.ingest_live_odds",
        #     "schedule": 300.0,
        # },
        # "generate-predictions-daily": {
        #     "task": "app.tasks.predictions.generate_daily_predictions",
        #     "schedule": crontab(hour=3, minute=0),
        # },
    },
)
