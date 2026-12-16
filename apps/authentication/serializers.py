from apps.common.exceptions import RaiseException
from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User
from rest_framework.exceptions import (
    AuthenticationFailed,
    PermissionDenied
)
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.hashers import check_password
from google.oauth2 import id_token
from google.auth.transport import requests
from django.conf import settings


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs['email']
        password = attrs['password']

        user = authenticate(
            request=self.context['request'],
            email=email,
            password=password
        )

        if user is None:
            raise AuthenticationFailed(
                "Invalid email or password."
            )
    
        if not user.is_active:
            raise PermissionDenied(
                'Your account is inactive.'
            )
        attrs['user'] = user

        return attrs


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    full_name = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs['email']

        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError(
                "This email is already registered."
            )

        validate_password(attrs['password'])

        return attrs


class ProfilSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["profile_photo", 'full_name', 'email']


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField()
    new_password = serializers.CharField()
    new_password_confirm = serializers.CharField()

    def validate(self, attrs):
        old = attrs["old_password"]
        new = attrs["new_password"]
        new_c = attrs["new_password_confirm"]

        user = self.context["request"].user

        if not check_password(old, user.password):
            raise serializers.ValidationError(
                {"old_password": "Old password is incorrect."}
            )

        if new != new_c:
            raise serializers.ValidationError(
                {"new_password_confirm": "New passwords do not match."}
            )

        validate_password(new, user=user)

        return attrs



class GoogleLoginSerializer(serializers.Serializer):
    credential = serializers.CharField(write_only=True)

    def validate(self, attrs):
        credential = attrs["credential"]

        try:
            google_user = id_token.verify_oauth2_token(
                credential,
                requests.Request(),
                settings.GOOGLE_CLIENT_ID
            )
        except ValueError:
            raise AuthenticationFailed(
                "Invalid Google authentication token."
            )

        if not google_user.get("email_verified"):
            raise AuthenticationFailed(
                "Google email is not verified."
            )

        google_id = google_user.get("sub")
        email = google_user.get("email", "").strip().lower()
        full_name = google_user.get("name") or email.split("@")[0]

        if not google_id or not email:
            raise AuthenticationFailed(
                "Google account information is incomplete."
            )

        attrs["google_id"] = google_id
        attrs["email"] = email
        attrs["full_name"] = full_name

        return attrs
