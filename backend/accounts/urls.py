from django.urls import path
from .views import (
    ApiRootView, RegisterRequestView, LoginView, MeView, ProfileUpdateView,
    PasswordChangeView, RequestResetCodeView, ConfirmResetCodeView,
    AdminUsersListCreate, AdminUserDetail,
    AdminRegListView, AdminRegApproveView, AdminRegRejectView,
    SafeTokenRefreshView
)

urlpatterns = [
    path("", ApiRootView.as_view()),
    path("auth/register-request/", RegisterRequestView.as_view()),
    path("auth/login/", LoginView.as_view()),
    path("auth/me/", MeView.as_view()),
    path("auth/profile/", ProfileUpdateView.as_view()),
    path("auth/password/change/", PasswordChangeView.as_view()),
    path("auth/password/request-code/", RequestResetCodeView.as_view()),
    path("auth/password/confirm/", ConfirmResetCodeView.as_view()),
    path("auth/token/refresh/", SafeTokenRefreshView.as_view(), name="token_refresh"),

    path("admin/users/", AdminUsersListCreate.as_view()),
    path("admin/users/<int:pk>/", AdminUserDetail.as_view()),

    path("admin/registration-requests/", AdminRegListView.as_view()),
    path("admin/registration-requests/<int:pk>/approve/", AdminRegApproveView.as_view()),
    path("admin/registration-requests/<int:pk>/reject/", AdminRegRejectView.as_view()),
]