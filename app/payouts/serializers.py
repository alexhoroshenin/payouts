from decimal import Decimal
from rest_framework import serializers

from .models import Payout
from django.contrib.auth import get_user_model

User = get_user_model()


class PayoutSerializer(serializers.ModelSerializer):
    owner = serializers.SerializerMethodField()
    amount = serializers.DecimalField(
        max_digits=14, decimal_places=2, min_value=Decimal(0.01)
    )

    class Meta:
        model = Payout
        fields = [
            "id",
            "owner",
            "amount",
            "currency",
            "recipient_details",
            "status",
            "description",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "owner"]

    def get_owner(self, obj: Payout) -> User | None:
        if self.context["request"].user.is_authenticated:
            return self.context["request"].user
        else:
            return None
