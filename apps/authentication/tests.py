from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse

from apps.authentication.models import User


class RegisterViewTest(APITestCase):

    def setUp(self):
        self.url = reverse('register')

        self.user_data = {
            "email": "test@example.com",
            "full_name": "Test User",
            "password": "Test@12345"
        }

    def test_register_success(self):
        response = self.client.post(
            self.url,
            self.user_data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['success'], True)
        self.assertEqual(
            response.data['message'],
            "User registered successfully."
        )

        self.assertTrue(
            User.objects.filter(email=self.user_data['email']).exists()
        )

        self.assertIn('access', response.data['data'])
        self.assertIn('refresh', response.data['data'])

    def test_register_duplicate_email(self):
        User.objects.create_user(**self.user_data)

        response = self.client.post(
            self.url,
            self.user_data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['success'], False)
        self.assertEqual(
            response.data['message'],
            "This email is already registered."
        )

    def test_register_missing_email(self):
        data = self.user_data.copy()
        data.pop('email')

        response = self.client.post(
            self.url,
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data['message'])

    def test_register_missing_password(self):
        data = self.user_data.copy()
        data.pop('password')

        response = self.client.post(
            self.url,
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_invalid_email(self):
        data = self.user_data.copy()
        data['email'] = 'invalid-email'

        response = self.client.post(
            self.url,
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginViewTest(APITestCase):

    def setUp(self):
        self.url = reverse('login')

        self.email = 'test@example.com'
        self.password = 'Test@12345'

        self.user = User.objects.create_user(
            email=self.email,
            password=self.password,
            full_name='Test User'
        )

    def test_login_success(self):
        response = self.client.post(
            self.url,
            {
                "email": self.email,
                "password": self.password
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['success'], True)
        self.assertEqual(
            response.data['message'],
            "Loggined succesfully."
        )

        self.assertIn('access', response.data['data'])
        self.assertIn('refresh', response.data['data'])

    def test_login_invalid_password(self):
        response = self.client.post(
            self.url,
            {
                "email": self.email,
                "password": "Wrong@12345"
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response.data['success'], False)

    def test_login_unregistered_email(self):
        response = self.client.post(
            self.url,
            {
                "email": "unknown@example.com",
                "password": self.password
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_missing_email(self):
        response = self.client.post(
            self.url,
            {
                "password": self.password
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_missing_password(self):
        response = self.client.post(
            self.url,
            {
                "email": self.email
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)