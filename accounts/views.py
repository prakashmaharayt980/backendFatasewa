from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User,UserRole,RoleMenu
from .serializers import (RegisterSerializer, 
                          UserSerializer, 
                          ChangePasswordSerializer,
                          StaffUserCreateSerializer,
                          StaffUserListSerializer,
                          UserRoleSerializer,
                          RoleCreateWithMenuSerializer,
                          RoleMenuReadSerializer,)
from django.core.paginator import Paginator
from .permissions import HasMenuPermission
from django.db import transaction
from django.db.models import F

from dj_rest_auth.registration.views import SocialLoginView
from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from allauth.socialaccount.providers.facebook.views import FacebookOAuth2Adapter
import ast
from django.shortcuts import get_object_or_404
import logging



logger = logging.getLogger('django')


# ------------------------ HELPER ------------------------
def get_jwt_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        "access_token": str(refresh.access_token),
        "refresh_token": str(refresh),
        "user": UserSerializer(user).data
    }


# ------------------------ REGISTER ------------------------
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "User registered successfully"}, status=status.HTTP_201_CREATED)


# ------------------------ CLIENT LOGIN ------------------------
class ClientLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")

        if not email or not password:
            return Response({"detail": "Email and password required"}, status=400)

        user = authenticate(request, email=email, password=password)
        if not user:
            return Response({"detail": "Invalid credentials"}, status=401)

        if user.is_staff:
            return Response({"detail": "Admins must use admin login API"}, status=403)

        return Response(get_jwt_for_user(user), status=200)


# ------------------------ ADMIN LOGIN ------------------------
class AdminLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")

        print(email)
        print(password)

        if not email or not password:
            return Response({"detail": "Email and password required"}, status=400)

        user = authenticate(request, email=email, password=password)
        if not user:
            return Response({"detail": "Invalid credentials"}, status=401)

        if not user.is_staff:
            return Response({"detail": "You are not allowed to login as admin"}, status=403)

        return Response(get_jwt_for_user(user), status=200)


# ------------------------ GOOGLE LOGIN ------------------------
class GoogleLogin(SocialLoginView):
    adapter_class = GoogleOAuth2Adapter
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        user = self.sociallogin.user  # Corrected
        if not user.is_staff:
            return Response(get_jwt_for_user(user), status=200)
        return Response({"detail": "Admins cannot login here"}, status=403)


# ------------------------ FACEBOOK LOGIN ------------------------
class FacebookLogin(SocialLoginView):
    adapter_class = FacebookOAuth2Adapter
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        user = self.sociallogin.user
        if not user.is_staff:
            return Response(get_jwt_for_user(user), status=200)
        return Response({"detail": "Admins cannot login here"}, status=403)


# ------------------------ LOGOUT ------------------------
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            token = RefreshToken(refresh_token)
            token.blacklist()
        except Exception:
            return Response({"detail": "Invalid token"}, status=400)

        return Response({"detail": "Logout successful"}, status=200)


# ------------------------ PROFILE ------------------------
class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


# ------------------------ CHANGE PASSWORD ------------------------
class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)

        user = request.user
        user.set_password(serializer.validated_data["new_password"])
        user.save()

        return Response({"detail": "Password changed successfully."}, status=200)



# class StaffUserCreateAPIView(APIView):
#     permission_classes = [HasMenuPermission]

#     @transaction.atomic
#     def post(self, request):

#         try:
#             serializer = StaffUserCreateSerializer(data=request.data)
#             serializer.is_valid(raise_exception=True)

#             user = serializer.save()

#             return Response(
#                 {
#                     "message": "Staff user created successfully",
#                     "user_id": user.id,
#                     "email": user.email
#                 },
#                 status=status.HTTP_201_CREATED
#             )
        
#         except Exception as e:
#             logger.error(str(e),exc_info=True)
#             return Response(
#                 {
#                     'message': "Internal Server Error"
#                 },
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )
    

class StaffUserCreateAPIView(APIView):
    permission_classes = []

    @transaction.atomic
    def post(self, request):
        try:
            data = request.data

            name = data.get("username")
            email = data.get("email")
            password = data.get("password")
            role_ref_id = data.get("role_id")
            is_active = data.get("status", True)

            if is_active == 'active':
                is_active = True
            else:
                is_active = False

            # ---------- Basic validations ----------
            if not all([name, email, password, role_ref_id]):
                return Response(
                    {"message": "name, email, password and role are required"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if User.objects.filter(email=email).exists():
                return Response(
                    {"message": "User with this email already exists"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # ---------- Fetch Role ----------
            try:
                role = UserRole.objects.get(reference_id=role_ref_id)
            except UserRole.DoesNotExist:
                return Response(
                    {"message": "Invalid role reference_id"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # ---------- Create User ----------
            user = User(
                name=name,
                email=email,
                is_active=is_active,
                is_staff=True,
                role=role
            )
            user.set_password(password)
            user.save()

            return Response(
                {
                    "message": "Staff user created successfully",
                    "user_id": user.id,
                    "email": user.email,
                    "role": role.reference_id
                },
                status=status.HTTP_201_CREATED
            )

        except Exception as e:
            logger.error("Staff user creation failed", exc_info=True)
            return Response(
                {"message": "Internal Server Error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )








class StaffUserListAPIView(APIView):
    permission_classes = [HasMenuPermission]

    def get(self, request):
        queryset = (
            User.objects
            .filter(is_staff=True)
            # .order_by("-created_at")
            .prefetch_related("user_roles__role")
        )

        page_number = request.GET.get("page", 1)
        page_size = int(request.GET.get("page_size", 10))

        paginator = Paginator(queryset, page_size)
        page_obj = paginator.get_page(page_number)

        serializer = StaffUserListSerializer(page_obj, many=True)

        return Response(
            {
                "count": paginator.count,
                "total_pages": paginator.num_pages,
                "current_page": page_obj.number,
                "results": serializer.data,
            },
            status=status.HTTP_200_OK
        )


class UserRolesCreateAPIView(APIView):

    @transaction.atomic
    def post(self,request,*args,**kwargs):
        serializer = UserRoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        serializer.save()
        response_msg = {
            "message": "Role created successfully"
        }

        return Response(response_msg,status=status.HTTP_201_CREATED)


# class UserRolesListAPIView(APIView):

#     def get(self,request,format=None):
#         roles = list(UserRole.objects.filter(is_active=True).annotate(referenceId = F('reference_id')).values('referenceId','name'))

#         response_msg = {
#             'data': roles
#         }
#         return Response(response_msg,status=status.HTTP_200_OK)


# class UserRolesFindByIdView(APIView):
    
#     def get(self,request,pk):
#         try:
#             role = UserRole.objects.filter(reference_id=pk)
#             if role.exists():
#                 role_data = list(role.annotate(referenceId = F('reference_id'),isActive=F('is_active')).values('referenceId','name','code','description','isActive'))
#                 response_data = {
#                     'message': 'success',
#                     'data': role_data
#                 }
#                 return Response(response_data,status=status.HTTP_200_OK)
#             else:
#                 response_data = {
#                     'message': 'Data not found',
#                     'description': 'Data not found for role'
#                 }
#                 return Response(response_data,status=status.HTTP_404_NOT_FOUND)

#         except Exception as e:
#             response_data = {
#                 'message': 'Internal Server Error'
#             }
#             return Response(response_data,status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UserRoleFindByIdAPIView(APIView):
    """
    Retrieve UserRole by ID or reference_id
    """

    def get(self, request, identifier):
        if identifier.isdigit():
            role = get_object_or_404(UserRole, pk=int(identifier))
        else:
            role = get_object_or_404(UserRole, reference_id=identifier)

        serializer = UserRoleSerializer(role)
        return Response(serializer.data, status=status.HTTP_200_OK)

        

class UserRoleEditAPIView(APIView):
    """
    Update UserRole
    """

    def put(self, request, pk):
        role = get_object_or_404(UserRole, pk=pk)
        serializer = UserRoleSerializer(role, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)



class UserRoleDeleteAPIView(APIView):
    """
    Delete UserRole
    """

    def delete(self, request, pk):
        role = get_object_or_404(UserRole, pk=pk)

        if role.is_system_role:
            return Response(
                {"detail": "System roles cannot be deleted."},
                status=status.HTTP_403_FORBIDDEN,
            )

        role.delete()
        return Response(
            {"detail": "Role deleted successfully."},
            status=status.HTTP_204_NO_CONTENT,
        )





# class RoleMenuSaveAPIView(APIView):
#     """
#     Create / Update Role Menu Permissions
#     """

#     def post(self, request):

#         try:
#             serializer = RoleCreateWithMenuSerializer(data=request.data)
#             serializer.is_valid(raise_exception=True)
#             serializer.save()

#             return Response(
#                 {"detail": "Role permissions saved successfully."},
#                 status=status.HTTP_200_OK
#             )
#         except Exception as e:
#             logger.error(str(e),exc_info=True)
#             return Response(
#                 {'detail': 'Internal Server Error'},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )


class RoleCreateWithPermissionsAPIView(APIView):
    """
    Create Role + RoleMenu permissions (NO serializer)
    Payload-driven RBAC
    """

    @transaction.atomic
    def post(self, request):
        data = request.data

        # -------------------------
        # 1️⃣ Basic payload checks
        # -------------------------
        role_name = data.get("name")
        permissions = data.get("permissions")
        is_active = data.get("is_active", True)

        if not role_name:
            return Response(
                {"error": "Role name is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not isinstance(permissions, dict) or not permissions:
            return Response(
                {"error": "Permissions must be a non-empty object"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # -------------------------
        # 2️⃣ Create Role
        # -------------------------


        role = UserRole.objects.create(
            name=role_name.strip(),
            is_active=is_active,
        )

        # -------------------------
        # 3️⃣ Create / Update RoleMenu rows
        # -------------------------
        role_menus_created = 0

        for menu_key, actions in permissions.items():
            if not isinstance(actions, dict):
                continue

            menu_url = f"/{menu_key}"

            RoleMenu.objects.update_or_create(
                role=role,
                menu_url=menu_url,
                defaults={
                    "menu_name": menu_key.replace("_", " ").title(),
                    "is_create": bool(actions.get("create", False)),
                    "is_read": bool(actions.get("read", False)),
                    "is_update": bool(actions.get("update", False)),
                    "is_delete": bool(actions.get("delete", False)),
                    "is_active": True,
                },
            )

            role_menus_created += 1

        # -------------------------
        # 4️⃣ Final response
        # -------------------------
        return Response(
            {
                "message": "Role and permissions created successfully",
                "role": {
                    "referenceId": role.reference_id,
                    "name": role.name,
                    "isActive": role.is_active,
                },
            },
            status=status.HTTP_201_CREATED,
        )


class RoleMenuListAPIView(APIView):
    """
    Return role name and reference_id only
    Used for dropdowns / role selection
    """

    def get(self, request):
        roles = (
            UserRole.objects
            .filter(is_active=True)
            .only("name", "reference_id")
            .order_by("name")
        )

        role_ids = [r.reference_id for r in roles]

        role_menus = RoleMenu.objects.filter(role__reference_id__in=role_ids).select_related("role").order_by("menu_name")


        menus_by_role = {}
        for rm in role_menus:
            menus_by_role.setdefault(rm.role.reference_id, []).append({
                rm.menu_name : {
                    "create": rm.is_create,
                    "read": rm.is_read,
                    "update": rm.is_update,
                    "delete": rm.is_delete,
                }
                
            })

        # Build final response
        response_data = []
        for role in roles:
            response_data.append({
                "name": role.name,
                "id": role.reference_id,
                "permissions": menus_by_role.get(role.reference_id, []),
                "is_active": role.is_active
            })


        return Response(response_data, status=status.HTTP_200_OK)


class RoleMenuByRoleAPIView(APIView):
    def get(self, request, role_id):
        qs = RoleMenu.objects.filter(
            role_id=role_id,
            is_active=True
        )
        serializer = RoleMenuReadSerializer(qs, many=True)
        return Response(serializer.data)
