from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User
from accounts.models import UserRole, UserRoleMapping
from .models import UserRole,RoleMenu
from django.db import transaction


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=True,
        min_length=8,

        style={"input_type": "password"}
    )

    class Meta:
        model = User
        fields = ('email', 'password', 'name', 'phone', 'address')

    def validate_email(self, value):
        """
        Check if email already exists.
        """
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")

        user = User(
            email=validated_data["email"],
            name=validated_data.get("name"),
            phone=validated_data.get("phone"),
            address=validated_data.get("address"),
        )
        user.set_password(password)   # HASHES PASSWORD
        user.save()

        return user

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'name', 'phone', 'address', 'date_joined', 'is_staff')
        read_only_fields = ('id', 'email', 'date_joined', 'is_staff')


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(required=True, write_only=True, min_length=8, validators=[validate_password])
    new_password_confirm = serializers.CharField(required=True, write_only=True)

    def validate(self, data):
        if data['new_password'] != data['new_password_confirm']:
            raise serializers.ValidationError({"new_password": "New passwords do not match."})
        return data

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect.")
        return value
    



class StaffUserCreateSerializer(serializers.Serializer):
    email = serializers.EmailField()
    # username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True)
    name = serializers.CharField(max_length=255)
    # role_ids = serializers.ListField(
    #     child=serializers.IntegerField(),
    #     allow_empty=False
    # )

    role_id = serializers.IntegerField()

    is_active = serializers.BooleanField(default=True)

    def validate_role_id(self, role_id):
        roles = UserRole.objects.filter(reference_id=role_id, is_active=True)
        if roles.count() != len(role_id):
            raise serializers.ValidationError("Invalid or inactive role provided")
        return roles.first().id

    def create(self, validated_data):
        role_id = validated_data.pop("role_id")
        password = validated_data.pop("password")

        user = User.objects.create(
            **validated_data,
            is_staff=True,          # IMPORTANT
            user_type="staff"       # if you have this field
        )
        user.set_password(password)
        user.save()

        UserRoleMapping.objects.create(user=user,role_id=role_id)

        UserRoleMapping.objects.bulk_create([
            UserRoleMapping(user=user, role_id=role_id)
        ])

        return user


class StaffUserListSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "name",
            "is_active",
            "roles",
        ]

    def get_roles(self, obj):
        return list(
            obj.user_roles.select_related("role")
            .values(
                "role__reference_id",
                "role__name",
            )
        )


class UserRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserRole
        fields = (
            "id",
            "reference_id",
            "name",
            "code",
            "description",
            "is_system_role",
            "is_active",
            "created_at",
        )
        read_only_fields = (
            "id",
            "reference_id",
            "is_system_role",
            "created_at",
        )

    # --------------------
    # Field validations
    # --------------------

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Role name cannot be empty.")
        return value

    def validate_code(self, value):
        value = value.strip().upper()
        if not value:
            raise serializers.ValidationError("Role code cannot be empty.")
        return value

    # --------------------
    # Object validation
    # --------------------

    def validate(self, attrs):
        """
        Handle uniqueness for both create & update
        """
        instance = self.instance

        name = attrs.get("name")
        code = attrs.get("code")

        if name:
            qs = UserRole.objects.filter(name__iexact=name)
            if instance:
                qs = qs.exclude(pk=instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"name": "Role with this name already exists."}
                )

        if code:
            qs = UserRole.objects.filter(code__iexact=code)
            if instance:
                qs = qs.exclude(pk=instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"code": "Role with this code already exists."}
                )

        return attrs

    # --------------------
    # Create
    # --------------------

    def create(self, validated_data):
        """
        Prevent API users from creating system roles
        """
        validated_data["is_system_role"] = False
        return super().create(validated_data)

    # --------------------
    # Update
    # --------------------

    def update(self, instance, validated_data):
        """
        Prevent changing system role flag
        """
        validated_data.pop("is_system_role", None)
        return super().update(instance, validated_data)



# role actions serializesr


class RoleMenuItemSerializer(serializers.Serializer):
    menu_name = serializers.CharField(max_length=100)
    # menu_url = serializers.CharField(max_length=255)

    is_create = serializers.BooleanField(default=False)
    is_read = serializers.BooleanField(default=False)
    is_update = serializers.BooleanField(default=False)
    is_delete = serializers.BooleanField(default=False)


class RoleCreateWithMenuSerializer(serializers.Serializer):
    # ---- Role fields ----
    name = serializers.CharField(max_length=50)
    # description = serializers.CharField(required=False, allow_blank=True)
    is_active = serializers.BooleanField(default=True)

    # ---- Menu permissions ----
    permissions = RoleMenuItemSerializer(many=True)

    # --------------------
    # Validation
    # --------------------
    # def validate_code(self, value):
    #     value = value.strip().upper()
    #     if UserRole.objects.filter(code__iexact=value).exists():
    #         raise serializers.ValidationError("Role code already exists.")
    #     return value

    def validate_name(self, value):
        value = value.strip()
        if UserRole.objects.filter(name__iexact=value).exists():
            raise serializers.ValidationError("Role name already exists.")
        return value

    def validate(self, attrs):
        urls = [m["menu_name"] for m in attrs["permissions"]]
        if len(urls) != len(set(urls)):
            raise serializers.ValidationError(
                "Duplicate menu name values are not allowed."
            )
        return attrs

    # --------------------
    # Create Role + Menus
    # --------------------
    @transaction.atomic
    def create(self, validated_data):
        menus_data = validated_data.pop("menus")

        # 1️⃣ Create Role
        role = UserRole.objects.create(
            name=validated_data["name"],
            is_active=validated_data.get("is_active", True),
        )

        # 2️⃣ Create RoleMenu permissions
        for item in menus_data:
            RoleMenu.objects.update_or_create(
                role=role,
                menu_url=item["menu_url"],
                defaults={
                    "menu_name": item["menu_name"],
                    "is_create": item["is_create"],
                    "is_read": item["is_read"],
                    "is_update": item["is_update"],
                    "is_delete": item["is_delete"],
                    "is_active": True,
                },
            )

        return role



class RoleMenuReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoleMenu
        fields = (
            "menu_name",
            "menu_url",
            "is_create",
            "is_read",
            "is_update",
            "is_delete",
        )
