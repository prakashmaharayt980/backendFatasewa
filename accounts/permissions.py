# accounts/permissions.py
from rest_framework.permissions import BasePermission
from accounts.models import RoleMenu

METHOD_ACTION_MAP = {
    "POST": "is_create",
    "GET": "is_read",
    "PUT": "is_update",
    "PATCH": "is_update",
    "DELETE": "is_delete",
}

class HasMenuPermission(BasePermission):

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        action_flag = METHOD_ACTION_MAP.get(request.method)
        if not action_flag:
            return False

        request_path = request.path

        return RoleMenu.objects.filter(
            role__userrolemapping__user=user,
            menu_url=request_path,
            is_active=True,
            **{action_flag: True}
        ).exists()
