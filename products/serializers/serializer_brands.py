
from rest_framework import serializers
from products.models import Brand
# --------------------
# BRAND
# --------------------
class BrandSerializer(serializers.ModelSerializer):

    id = serializers.CharField(source='reference_id',read_only=True)
    class Meta:
        model = Brand
        fields = '__all__'