from django.urls import path
from .views import (
    RegisterView,
    ClientLoginView,
    AdminLoginView,
    LogoutView,
    UserProfileView,
    ChangePasswordView,
    StaffUserCreateAPIView,
    StaffUserListAPIView,
    RoleCreateWithPermissionsAPIView,
    RoleMenuByRoleAPIView,
    RoleMenuListAPIView

)
from .googlelogin import GoogleLoginAPIView
from .facebooklogin import FacebookLoginAPIView
from rest_framework_simplejwt.views import TokenRefreshView
urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
  path("social/google/", GoogleLoginAPIView.as_view(), name="google-login"),
    path("social/facebook/", FacebookLoginAPIView.as_view(), name="facebook-login"),
    path("client/login/", ClientLoginView.as_view(), name="client-login"),
    path("admin/login/", AdminLoginView.as_view(), name="admin-login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path("profile/", UserProfileView.as_view(), name="profile"),
    path("change-password/", ChangePasswordView.as_view(), name="change-password"),

    path('staff/create',StaffUserCreateAPIView.as_view(),name='staff-create'),
    path('staff/list',StaffUserListAPIView.as_view(),name='staff-list'),

    path('roles/list',RoleMenuListAPIView.as_view(),name='staff-roles'),

    path("roles/create", RoleCreateWithPermissionsAPIView.as_view()),
    path("roles/<int:role_id>/menus/", RoleMenuByRoleAPIView.as_view()),
]
