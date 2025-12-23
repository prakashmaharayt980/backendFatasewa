
from rest_framework import serializers
from products.models import Product,ProductImage,ProductVariant,Category,Brand,Vendor
# PRODUCT IMAGE
# --------------------
class ProductImageSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='reference_id',read_only=True)
    class Meta:
        model = ProductImage
        fields = '__all__'


# --------------------
# PRODUCT VARIANT
# --------------------
class ProductVariantSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='reference_id',read_only=True)
    class Meta:
        model = ProductVariant
        fields = '__all__'


# --------------------
# PRODUCT
# --------------------
class ProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)
    id = serializers.CharField(source='reference_id',read_only=True)

    category = serializers.CharField(source='category.reference_id')
    brand = serializers.CharField(source='brand.reference_id')
    vendor = serializers.CharField(source='vendor.reference_id')



    def validate_category(self,value):
        category = Category.objects.filter(reference_id=value)
        if category.exists():
            return category.first().id
        else:
            raise ValueError("Invalid value for category")
        
    def validate_brand(self,value):
        brand = Brand.objects.filter(reference_id=value)
        if brand.exists():
            return brand.first().id
        else:
            raise ValueError("Invalid value for brand")
    
    def validate_vendor(self,value):
        vendor = Vendor.objects.filter(reference_id=value)
        if vendor.exists():
            return vendor.first().id
        else:
            raise ValueError("Invalid value for vendor")
    


    class Meta:
        model = Product
        fields = '__all__'
