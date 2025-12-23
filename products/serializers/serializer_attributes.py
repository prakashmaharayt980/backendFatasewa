# products/serializers/serializer_attributes.py

from rest_framework import serializers
from products.models import Attribute, AttributeGroup
from django.core.exceptions import ObjectDoesNotExist


class AttributeSerializer(serializers.ModelSerializer):
    # NEW: Accept array of group names from frontend
    group_names = serializers.ListField(
        child=serializers.CharField(max_length=255),
        write_only=True,
        required=False,
        allow_empty=True
    )

    # Read-only: return both IDs and names for convenience
    group_ids = serializers.SerializerMethodField(read_only=True)
    groups_att = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Attribute
        fields = [
            'id',
            'name',
            'group_names',         # input: ["Size", "Color"]
            'group_ids',           # output: [1, 3]
            'groups_att',    # output: [{"id": 1, "name": "Size"}, {"id": 3, "name": "Color"}]
            'attribute_type',
            'options',
            'is_active',
            'is_variant',
            'is_specification',
        ]

    def get_group_ids(self, obj):
        return [group.id for group in obj.groups.all()]

    def get_groups_att(self, obj):
        return [{"id": group.id, "name": group.name} for group in obj.groups.all()]

    def create(self, validated_data):
        group_names = validated_data.pop('group_names', [])

        attribute = Attribute.objects.create(**validated_data)

        if group_names:
            # Find groups by name
            groups = AttributeGroup.objects.filter(name__in=group_names)
            found_names = set(groups.values_list('name', flat=True))
            missing = set(group_names) - found_names
            if missing:
                raise serializers.ValidationError({
                    'group_names': f"These groups do not exist: {', '.join(missing)}"
                })
            attribute.groups.set(groups)

        return attribute

    def update(self, instance, validated_data):
        group_names = validated_data.pop('group_names', None)

        # Update scalar fields
        instance.name = validated_data.get('name', instance.name)
        instance.attribute_type = validated_data.get('attribute_type', instance.attribute_type)
        instance.options = validated_data.get('options', instance.options)
        instance.is_active = validated_data.get('is_active', instance.is_active)
        instance.is_variant = validated_data.get('is_variant', instance.is_variant)
        instance.is_specification = validated_data.get('is_specification', instance.is_specification)
        instance.save()

        # Handle group assignment by name
        if group_names is not None:
            if group_names:
                groups = AttributeGroup.objects.filter(name__in=group_names)
                found_names = set(groups.values_list('name', flat=True))
                missing = set(group_names) - found_names
                if missing:
                    raise serializers.ValidationError({
                        'group_names': f"These groups do not exist: {', '.join(missing)}"
                    })
                instance.groups.set(groups)
            else:
                instance.groups.clear()  # empty list = remove all

        return instance


class AttributeGroupSerializer(serializers.ModelSerializer):
    attributes = AttributeSerializer(many=True, read_only=True)

    class Meta:
        model = AttributeGroup
        fields = [
            'id',
            'name',
            'description',
            'categories',
            'is_active',           # ← Add this!
            'attributes',
        ]
        extra_kwargs = {
            'is_active': {'required': False},  # allow partial updates
        }

    # Handle create/update for M2M attributes if you allow editing them
    def create(self, validated_data):
        attributes_data = validated_data.pop('attributes', [])
        group = AttributeGroup.objects.create(**validated_data)
        group.attributes.set(attributes_data)
        return group

    def update(self, instance, validated_data):
        attributes_data = validated_data.pop('attributes', None)

        instance.name = validated_data.get('name', instance.name)
        instance.description = validated_data.get('description', instance.description)
        instance.is_active = validated_data.get('is_active', instance.is_active)  # ← Important
        instance.save()

        if attributes_data is not None:
            instance.attributes.set(attributes_data)

        return instance