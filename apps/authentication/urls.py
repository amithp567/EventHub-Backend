from django.urls import path
from .views import(
    LoginView,
    RegisterView,
    GetAddProfilePhotoView,
    ChangePassword,
    GoogleLoginView
)
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('token/refresh/', TokenRefreshView.as_view()),
    path('user/profile/', GetAddProfilePhotoView.as_view()),
    path('user/change-password/', ChangePassword.as_view()),
    path("auth/google/", GoogleLoginView.as_view(), name="google-login"),
]