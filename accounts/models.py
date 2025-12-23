from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.db import models
from django.contrib.auth.models import Permission
from django.conf import settings
import uuid
from datetime import datetime

def generate_uuid():
    return str(uuid.uuid4().hex)



class UserRole(models.Model):
    reference_id = models.CharField(max_length=32,default=generate_uuid)
    name = models.CharField(max_length=50, unique=True)
    # code = models.CharField(max_length=50, unique=True)  
    # description = models.TextField(blank=True)

    # is_system_role = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Users must have an email address')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        if not password:
            raise ValueError('Superusers must have a password.')
        return self.create_user(email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    role = models.ForeignKey(UserRole,on_delete=models.PROTECT,blank=True,null=True,related_name='user_roles')

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email
    
    def has_perm(self, perm, obj=None):
        if self.is_superuser:
            return True

        if super().has_perm(perm, obj):
            return True

        return Permission.objects.filter(
            codename=perm.split(".")[1],
            rolepermission__role__userrolemapping__user=self
        ).exists()






class RolePermission(models.Model):
    role = models.ForeignKey(
        "UserRole",
        on_delete=models.CASCADE,
        related_name="role_permissions"
    )
    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE
    )

    class Meta:
        db_table = "role_permissions"
        unique_together = ("role", "permission")


class UserRoleMapping(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="user_roles"
    )
    role = models.ForeignKey(
        "UserRole",
        on_delete=models.CASCADE
    )

    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "user_role_mapping"
        unique_together = ("user", "role")


class Menu(models.Model):
    reference_id = models.CharField(max_length=32,default=generate_uuid())

    name = models.CharField(max_length=100)

    # API or frontend route
    menu_url = models.CharField(max_length=255, unique=True)

    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        related_name="sub_menus",
        on_delete=models.CASCADE
    )

    node_level = models.PositiveSmallIntegerField(default=0)
    ordinal_number = models.PositiveIntegerField(default=0)

    is_default_menu = models.BooleanField(default=False)
    has_submenus = models.BooleanField(default=False)

    is_void = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        related_name="created_menus",
        on_delete=models.SET_NULL
    )
    created_at = models.DateTimeField(auto_now_add=True)

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        related_name="updated_menus",
        on_delete=models.SET_NULL
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "menus"
        ordering = ["ordinal_number"]

    def __str__(self):
        return self.name


class RoleMenu(models.Model):
    reference_id = models.CharField(
        max_length=32,
        default=generate_uuid,
        editable=False,
        unique=True
    )

    role = models.ForeignKey(
        "UserRole",
        on_delete=models.CASCADE,
        related_name="role_menus"
    )

    menu_name = models.CharField(max_length=100,blank=True,null=True)
    menu_url = models.CharField(max_length=255)

    is_create = models.BooleanField(default=False)
    is_read = models.BooleanField(default=False)
    is_update = models.BooleanField(default=False)
    is_delete = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(default=datetime.now())

    class Meta:
        db_table = "role_menu"
       

