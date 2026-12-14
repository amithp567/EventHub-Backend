from rest_framework.generics import (
    GenericAPIView
)
from rest_framework import status
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import (
    LoginSerializer,
    RegisterSerializer
)
from .models import User
from apps.common.responses import api_response
from rest_framework.permissions import AllowAny


class LoginView(GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data.get('user')

        refresh = RefreshToken.for_user(user)

        return api_response(
            message="Loggined succesfully.",
            data={
                "name" : user.full_name,
                "role" : user.role,
                "access" : str(refresh.access_token),
                "refresh" : str(refresh)
            }
        )


class RegisterView(GenericAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = User.objects.create_user(**serializer.validated_data)
        refresh = RefreshToken.for_user(user)

        return api_response(
            message = "User registered successfully.",
            data = {
                'name' : user.full_name,
                'role' : user.role,
                'access' : str(refresh.access_token),
                'refresh' : str(refresh)
            },
            status_code=201
        )




