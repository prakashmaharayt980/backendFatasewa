from django.db import models
from accounts.models import generate_uuid

class EMIBank(models.Model):

    reference_id = models.CharField(max_length=32,default=generate_uuid)

    name = models.CharField(
        max_length=100,
        unique=True
    )

    logo = models.ImageField(
        upload_to="emi_banks/logos/",
        null=True,
        blank=True
    )

    tenure = models.PositiveIntegerField(
        help_text="Tenure in months"
    )
    
    interest_rate= models.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text="Interest rate in percentage"
    )

    tenure = models.PositiveIntegerField(
        help_text="Tenure in months"
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "emi_banks"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} - {self.tenure} months"
