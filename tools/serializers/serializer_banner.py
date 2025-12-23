from rest_framework import serializers
from tools.models import Banner, BannerPosition


class BannerPositionSerializer(serializers.ModelSerializer):
    class Meta:
        model = BannerPosition
        fields = ["id", "name", "code", "description"]


class BannerListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = [
            "id",
            "title",
            "subtitle",
            "image",
            "link",
            "position",
        ]


class BannerCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = [
            "id",
            "title",
            "subtitle",
            "image",
            "link",
            "position",
            "is_active",
        ]

class BannerReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = [
            "id",
            "title",
            "subtitle",
            "image",
            "link",
            "position",
            "is_active",
        ]
