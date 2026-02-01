from rest_framework.filters import OrderingFilter
from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ModelViewSet

from payouts.services.processing import PayoutProcessingService
from payouts.tasks import process_payout_task

from .models import Payout
from .serializers import PayoutSerializer


class PayoutViewSet(ModelViewSet):
    """
    GET    /api/payouts/        — список заявок (фильтры: status, amount_min, amount_max; сортировка: ordering)
    GET    /api/payouts/{id}/   — заявка по id
    POST   /api/payouts/        — создание заявки
    PATCH  /api/payouts/{id}/   — частичное обновление
    DELETE /api/payouts/{id}/   — мягкое удаление
    """

    queryset = Payout.objects.all()
    serializer_class = PayoutSerializer
    permission_classes = [AllowAny]  #  TODO: Добавить авторизацию
    filter_backends = [OrderingFilter]
    ordering_fields = ["created_at"]
    ordering = ["-created_at"]

    def get_queryset(self):
        qs = super().get_queryset()
        status = self.request.query_params.get("status")
        if status:
            qs = qs.filter(status=status)
        amount_min = self.request.query_params.get("amount_min")
        if amount_min is not None:
            try:
                qs = qs.filter(amount__gte=amount_min)
            except (TypeError, ValueError):
                pass
        amount_max = self.request.query_params.get("amount_max")
        if amount_max is not None:
            try:
                qs = qs.filter(amount__lte=amount_max)
            except (TypeError, ValueError):
                pass
        return qs

    def perform_destroy(self, instance: Payout) -> None:
        PayoutProcessingService(instance.id).soft_delete()

    def perform_create(self, serializer: PayoutSerializer) -> None:
        instance = serializer.save()
        process_payout_task.apply_async(
            args=[instance.id, self.request.request_id], countdown=1
        )

    def perform_update(self, serializer: PayoutSerializer) -> None:
        instance = serializer.save()
        PayoutProcessingService(instance.id, self.request.request_id).update_payout(
            serializer.validated_data
        )
