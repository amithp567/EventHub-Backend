from apps.common.exceptions import RaiseException
from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User
from rest_framework.exceptions import (
    AuthenticationFailed,
    PermissionDenied
)
from django.contrib.auth.password_validation import validate_password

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
    