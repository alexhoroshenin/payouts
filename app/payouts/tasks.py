from celery_app import app
from .models import Payout
from django.conf import settings
from payouts.services.processing import PayoutProcessingService
from payouts.exceptions import PayoutProcessingError


@app.task(
    track_started=True,
    time_limit=settings.DEFAULT_TASK_TIME_LIMIT,
    autoretry_for=(Payout.DoesNotExist, PayoutProcessingError),
    retry_backoff=settings.DEFAULT_TASK_RETRY_BACKOFF,
    max_retries=settings.DEFAULT_TASK_MAX_RETRIES,
)
def process_payout_task(payout_id: int, request_id: str) -> None:
    payout_service = PayoutProcessingService(payout_id, request_id)
    payout_service.process()
