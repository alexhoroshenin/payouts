from decimal import Decimal
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from django.utils import timezone
from django.forms.models import model_to_dict


PAYOUT_TRACKED_FIELDS = (
    "owner_id",
    "currency",
    "recipient_details",
    "status",
    "amount",
    "description",
    "deleted_at",
)


class PayoutManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(deleted_at__isnull=True)

    def with_deleted(self):
        return super().get_queryset()


class PayoutStatus(models.TextChoices):
    CREATED = "created", "Создана"
    PROCESSING = "processing", "В обработке"
    COMPLETED = "completed", "Выполнена"
    FAILED = "failed", "Ошибка"
    CANCELLED = "cancelled", "Отменена"
    DELETED = "deleted", "Удалена"


class Currency(models.TextChoices):
    RUB = "RUB", "RUB"
    USD = "USD", "USD"
    EUR = "EUR", "EUR"


class Payout(models.Model):
    owner = models.ForeignKey(
        get_user_model(),
        on_delete=models.RESTRICT,
        related_name="+",
        null=True,
        blank=True,
    )
    currency = models.CharField(max_length=3, choices=Currency.choices)
    recipient_details = models.TextField(help_text="Данные получателя")
    status = models.CharField(
        max_length=20, choices=PayoutStatus.choices, default=PayoutStatus.CREATED
    )
    amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(Decimal(0.01))],
        help_text="Сумма должна быть больше нуля.",
    )
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = PayoutManager()

    class Meta:
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return f"[{self.status}] Заявка #{self.pk}: {self.amount} {self.currency})"

    def to_dict(self) -> dict:
        return model_to_dict(self)

    def soft_delete(self) -> None:
        self.deleted_at = timezone.now()
        self.save()
