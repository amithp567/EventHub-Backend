import uuid
from django.db import models
from django.contrib.auth.models import (
    AbstractUser, 
    BaseUserManager
)
from django.contrib.auth.password_validation import validate_password


class Role(models.TextChoices):

    SUPER_ADMIN = 'SUPER_ADMIN', 'Super admin'
    ADMIN = 'ADMIN', 'Admin'
    USER = 'USER', 'User'


class UserManager(BaseUserManager):

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required.")
        
        extra_fields['role'] = Role.USER
        extra_fields['is_staff'] = False
        extra_fields['is_superuser'] = False

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        validate_password(password, user)
        user.set_password(password)

        user.save(using=self._db)

        return user

    def create_superuser(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required.")

        extra_fields['role'] = Role.SUPER_ADMIN
        extra_fields['is_staff'] = True
        extra_fields['is_superuser'] = True

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        validate_password(password, user)
        user.set_password(password)

        user.save(using=self._db)

        return user


class User(AbstractUser):

    username = None

    id = models.UUIDField(
        primary_key=True,
        editable=False,
        default=uuid.uuid4
    )

    email = models.EmailField(unique=True)

    full_name = models.CharField(max_length=128)

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.USER
    )

    profile_photo = models.ImageField(
        upload_to='profile-photo/',
        null=True,
        blank=True
    )
    
    google_id = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    objects = UserManager()

    def __str__(self):
        return self.email






