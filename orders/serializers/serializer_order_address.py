from rest_framework import serializers
from orders.models import Order
from orders.models import OrderAddress


class OrderAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderAddress
        exclude = ["id", "order", "created_at"]
