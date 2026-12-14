from datetime import timedelta
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.authentication.models import User
from apps.event.models import Event
from apps.booking.models import Booking, Status

class BookingAPITestCase(APITestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create(
            email='admin@test.com',
            password='Admin@12345',
            role='ADMIN'
        )
        cls.admin.set_password('Admin@12345')

        cls.user = User.objects.create_user(
            email='user@test.com',
            password='User@12345',
            role='USER'
        )

        cls.other_user = User.objects.create_user(
            email='other@test.com',
            password='Other@12345',
            role='USER'
        )

        cls.event = Event.objects.create(
            created_by=cls.admin,
            name='Python Conference',
            description='Python conference event',
            category='CONFERENCE',
            total_seats=100,
            available_seats=100,
            price=Decimal('500.00'),
            city='Kozhikode',
            venue='Convention Centre',
            date=timezone.now() + timedelta(days=5),
            duration=timedelta(hours=3)
        )

    def setUp(self):
        self.booking_url = reverse(
            'booking',
            kwargs={'pk': self.event.pk}
        )

        self.list_booking_url = reverse('list-my-booking')

    def create_booking(self, user=None, event=None, seats=2):
        return Booking.objects.create(
            event=event or self.event,
            user=user or self.user,
            seats=seats,
            total_amount=(event or self.event).price * seats,
            status=Status.CONFIRMED
        )


    def test_create_booking_success(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.booking_url,
            {'seats': 5},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertTrue(
            Booking.objects.filter(
                event=self.event,
                user=self.user,
                seats=5
            ).exists()
        )

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 95)

    def test_create_booking_negative_seats(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.booking_url,
            {'seats': -5},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 100)

    def test_create_booking_zero_seats(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.booking_url,
            {'seats': 0},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_create_booking_insufficient_seats(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.booking_url,
            {'seats': 150},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 100)

    def test_create_booking_invalid_event(self):
        self.client.force_authenticate(user=self.user)

        url = reverse(
            'booking',
            kwargs={'pk': '00000000-0000-0000-0000-000000000000'}
        )

        response = self.client.post(
            url,
            {'seats': 2},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_create_booking_unauthenticated(self):
        response = self.client.post(
            self.booking_url,
            {'seats': 2},
            format='json'
        )

        self.assertIn(
            response.status_code,
            [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN]
        )


    def test_list_my_bookings(self):
        self.client.force_authenticate(user=self.user)

        my_booking = self.create_booking(user=self.user)
        self.create_booking(user=self.other_user)

        response = self.client.get(self.list_booking_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertContains(response, str(my_booking.id))

        other_booking = Booking.objects.get(user=self.other_user)
        self.assertNotContains(response, str(other_booking.id))

    def test_list_bookings_unauthenticated(self):
        response = self.client.get(self.list_booking_url)

        self.assertIn(
            response.status_code,
            [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN]
        )

    def test_list_bookings_empty(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(self.list_booking_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Booking.objects.filter(user=self.user).count(), 0)


    def test_cancel_booking_success(self):
        self.client.force_authenticate(user=self.user)

        booking = self.create_booking(
            user=self.user,
            seats=5
        )

        self.event.available_seats -= 5
        self.event.save(update_fields=['available_seats'])

        url = reverse(
            'booking-cancel',
            kwargs={'pk': booking.pk}
        )

        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        booking.refresh_from_db()
        self.event.refresh_from_db()

        self.assertEqual(booking.status, Status.CANCELLED)
        self.assertEqual(self.event.available_seats, 100)

    def test_cancel_another_users_booking(self):
        self.client.force_authenticate(user=self.user)

        booking = self.create_booking(user=self.other_user)

        url = reverse(
            'booking-cancel',
            kwargs={'pk': booking.pk}
        )

        response = self.client.post(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        booking.refresh_from_db()
        self.assertEqual(booking.status, Status.CONFIRMED)

    def test_cancel_already_cancelled_booking(self):
        self.client.force_authenticate(user=self.user)

        booking = self.create_booking(user=self.user)
        booking.status = Status.CANCELLED
        booking.save(update_fields=['status'])

        url = reverse(
            'booking-cancel',
            kwargs={'pk': booking.pk}
        )

        response = self.client.post(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_cancel_invalid_booking(self):
        self.client.force_authenticate(user=self.user)

        url = reverse(
            'booking-cancel',
            kwargs={'pk': '00000000-0000-0000-0000-000000000000'}
        )

        response = self.client.post(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_cancel_booking_unauthenticated(self):
        booking = self.create_booking(user=self.user)

        url = reverse(
            'booking-cancel',
            kwargs={'pk': booking.pk}
        )

        response = self.client.post(url)

        self.assertIn(
            response.status_code,
            [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN]
        )

    def test_cancel_booking_after_event_date(self):
        self.client.force_authenticate(user=self.user)

        booking = self.create_booking(user=self.user)

        self.event.date = timezone.now() - timedelta(days=1)
        self.event.save(update_fields=['date'])

        url = reverse(
            'booking-cancel',
            kwargs={'pk': booking.pk}
        )

        response = self.client.post(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        booking.refresh_from_db()
        self.assertEqual(booking.status, Status.CONFIRMED)