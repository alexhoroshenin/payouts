import logging
import time
from functools import cached_property

from django.conf import settings

from payouts.models import Payout, PayoutStatus


logger = logging.getLogger(__name__)


class PayoutProcessingService:
    def __init__(self, payout_id: int, request_id: str | None = None):
        self.payout_id = payout_id
        self.request_id = request_id

    @cached_property
    def payout(self) -> Payout:
        return Payout.objects.get(id=self.payout_id)

    def _wrap_log(self, message: str) -> str:
        return f"{message}. Request ID: {self.request_id}"

    def check_payout(self) -> None:
        # имитация проверки
        logger.info(self._wrap_log(f"Payout {self.payout_id} check completed."))

    def process(self) -> None:
        time.sleep(settings.PROCESSING_SLEEP_TIME)
        self.check_payout()
        self.payout.status = PayoutStatus.PROCESSING
        self.payout.save()
        logger.info(self._wrap_log(f"Payout {self.payout.id} processing completed."))

    def complete(self) -> None:
        self.payout.status = PayoutStatus.COMPLETED
        self.payout.save()
        logger.info(self._wrap_log(f"Payout {self.payout.id} completed."))

    def soft_delete(self) -> None:
        self.payout.soft_delete()
        logger.info(self._wrap_log(f"Payout {self.payout.id} soft deleted."))

    def update_payout(self, validated_data: dict) -> None:
        logger.info(self._wrap_log(f"Payout {self.payout.id} updated."))
