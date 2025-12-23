from django.db import models
from django.conf import settings
# from 
from accounts.models import generate_uuid

class FAQ(models.Model):

    FAQ_TYPE_CHOICES = (
        ("CATEGORY", "Category"),
        ("BRAND", "Brand"),
    )

    reference_id = models.CharField(max_length=32,default=generate_uuid)

    question = models.TextField()
    answer = models.TextField()

    faq_type = models.CharField(
        max_length=20,
        choices=FAQ_TYPE_CHOICES
    )

    category = models.ForeignKey(
        "products.Category",
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    brand = models.ForeignKey(
        "products.Brand",
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    is_active = models.BooleanField(default=True)
    # order = models.PositiveIntegerField(default=0)

    # created_by = models.ForeignKey(
    #     settings.AUTH_USER_MODEL,
    #     on_delete=models.SET_NULL,
    #     null=True
    # )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.question[:50]
