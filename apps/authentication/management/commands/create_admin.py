from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from getpass import getpass
from django.contrib.auth.hashers import make_password

User = get_user_model()

class Command(BaseCommand):
    help = "Create an admin user"

    def handle(self, *args, **options):

        email = input("Enter admin email: ")
        name = input("Enter admin name: ")
        password = getpass("Enter password: ")

        if User.objects.filter(email=email).exists():
            self.stdout.write(
                self.style.WARNING("User already exists.")
            )
            return

        try:
            User.objects.create(
                email=email,
                full_name=name,
                password=make_password(password),
                role='ADMIN'
            )

            self.stdout.write(
                self.style.SUCCESS("Admin created successfully.")
            )

        except IntegrityError:
            self.stdout.write(
                self.style.ERROR("Failed to create admin.")
            )