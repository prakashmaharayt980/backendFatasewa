from django.db import models
from accounts.models import generate_uuid

class PaymentGateway(models.Model):

    GATEWAY_TYPE_CHOICES = (
        ("DIGITAL_WALLET", "Digital Wallet"),
        ("BANK_TRANSFER", "Bank Transfer")
    )

    reference_id = models.CharField(max_length=32,default=generate_uuid)

    gateway_name = models.CharField(
        max_length=100,
        unique=True
    )

    type = models.CharField(
        max_length=20,
        choices=GATEWAY_TYPE_CHOICES
    )

    logo = models.ImageField(
        upload_to="payment_gateways/logos/",
        null=True,
        blank=True
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "payment_gateways"
        ordering = ["gateway_name"]

    def __str__(self):
        return self.gateway_name