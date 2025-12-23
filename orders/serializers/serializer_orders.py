

from rest_framework import serializers
from orders.models import Order


class OrderCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ["total_amount"]


class OrderStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=Order.STATUS_CHOICES
    )

    def validate(self, data):
        order = self.context["order"]
        current = order.status
        new = data["status"]

        allowed_transitions = {
            Order.STATUS_PENDING: [Order.STATUS_PROCESSING],
            Order.STATUS_PROCESSING: [Order.STATUS_SHIPPED],
            Order.STATUS_SHIPPED: [Order.STATUS_DELIVERED],
            Order.STATUS_DELIVERED: [],
        }

        if new not in allowed_transitions[current]:
            raise serializers.ValidationError(
                f"Invalid status transition: {current} → {new}"
            )

        return data


class OrderReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = [
            "id",
            "order_id",
            "total_amount",
            "status",
            "created_at",
        ]
