from rest_framework.generics import (
    GenericAPIView
)
from rest_framework import status
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import (
    LoginSerializer,
    RegisterSerializer,
    ProfilSerializer,
    ChangePasswordSerializer
)
from .models import User
from apps.common.responses import api_response
from rest_framework.permissions import AllowAny
from rest_framework.parsers import (
    MultiPartParser,
    FormParser,
    JSONParser
)
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.hashers import make_password
from django.db import transaction, IntegrityError
from .tasks import send_welcome_email
from .serializers import GoogleLoginSerializer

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
        transaction.on_commit(
            lambda: send_welcome_email.delay(str(user.id))
        )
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


class GetAddProfilePhotoView(GenericAPIView):
    parser_classes = [FormParser, MultiPartParser, JSONParser]
    serializer_class = ProfilSerializer
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        serializer = self.get_serializer(
            request.user,
            data=request.data, 
            partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return api_response(
            message="Profile updated successfully"
        )

    def get(self, request):
        user = request.user
        serializer = self.get_serializer(user)

        return api_response(
            data=serializer.data
        )


class ChangePassword(GenericAPIView):
    serializer_class = ChangePasswordSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"])

        return api_response(
            message="Password changed successfully."
        )



class GoogleLoginView(GenericAPIView):
    serializer_class = GoogleLoginSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        google_id = serializer.validated_data["google_id"]
        email = serializer.validated_data["email"]
        full_name = serializer.validated_data["full_name"]

        try:
            with transaction.atomic():

                user = User.objects.filter(
                    google_id=google_id
                ).first()

                if user is None:
                    user = User.objects.filter(
                        email__iexact=email
                    ).first()

                    if user:
                        if user.google_id and user.google_id != google_id:
                            raise AuthenticationFailed(
                                "This email is linked to another Google account."
                            )

                        user.google_id = google_id
                        user.save(update_fields=["google_id"])

                    else:
                        user = User(
                            email=email,
                            full_name=full_name,
                            google_id=google_id,
                            role="USER"
                        )
                        user.set_unusable_password()
                        user.save()

                if not user.is_active:
                    raise PermissionDenied(
                        "Your account is inactive."
                    )

        except IntegrityError:
            raise AuthenticationFailed(
                "Unable to create or link your Google account. Please try again."
            )

        refresh = RefreshToken.for_user(user)

        return api_response(
            message="Google login successful.",
            data={
                "name": user.full_name,
                "role": user.role,
                "access": str(refresh.access_token),
                "refresh": str(refresh)
            }
        )
