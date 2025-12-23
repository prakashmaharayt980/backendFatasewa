from rest_framework import serializers
from products.models import Vendor

class VendorSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='reference_id',read_only=True)
    class Meta:
        model = Vendor
        fields = '__all__'