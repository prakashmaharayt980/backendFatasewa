from django.db import models
from orders.models import Order


class OrderAddress(models.Model):
    ADDRESS_SHIPPING = "shipping"
    ADDRESS_BILLING = "billing"

    ADDRESS_TYPE_CHOICES = (
        (ADDRESS_SHIPPING, "Shipping"),
        (ADDRESS_BILLING, "Billing"),
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="addresses"
    )

    address_type = models.CharField(
        max_length=10,
        choices=ADDRESS_TYPE_CHOICES
    )

    full_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20)

    address_line_1 = models.CharField(max_length=255)
    address_line_2 = models.CharField(max_length=255, blank=True)

    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("order", "address_type")

    def __str__(self):
        return f"{self.address_type} - {self.order.order_id}"
