from datetime import timedelta
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from apps.authentication.models import User
from apps.event.models import Event



class EventAPITestCase(APITestCase):

    def setUp(self):
        self.admin = User.objects.create(
            email='admin@test.com',
            password="",
            role='ADMIN'
        )
        self.admin.set_password('Admin@12345')

        self.user = User.objects.create_user(
            email='user@test.com',
            password='User@12345',
            role='USER'
        )

        self.list_url = reverse('events-list-create')

        self.event = self.create_event()

    def create_event(self, **kwargs):
        event_data = {
            'created_by': self.admin,
            'name': 'Music Festival',
            'description': 'A music event',
            'duration': timedelta(hours=2),
            'city': 'Kochi',
            'venue': 'City Stadium',
            'category': 'CONCERT',
            'date': timezone.now().date(),
            'price': Decimal('500.00'),
            'total_seats': 100,
            'available_seats': 100,
        }

        event_data.update(kwargs)

        return Event.objects.create(**event_data)


    def test_event_list_success(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn('results', response.data['data'])

    def test_event_list_public_access(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_event_filter_by_category(self):
        self.create_event(
            name='Comedy Show',
            category='COMEDY'
        )

        response = self.client.get(
            self.list_url,
            {'category': 'COMEDY'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        results = response.data['data']['results']

        self.assertTrue(
            all(event['category'] == 'COMEDY' for event in results)
        )

    def test_event_filter_by_date_range(self):
        response = self.client.get(
            self.list_url,
            {
                'start_date': timezone.now().date().isoformat(),
                'end_date': timezone.now().date().isoformat()
            }
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_event_search_by_name(self):
        response = self.client.get(
            self.list_url,
            {'search': 'Music'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        results = response.data['data']['results']

        self.assertTrue(
            any(event['name'] == 'Music Festival' for event in results)
        )

    def test_event_ordering_by_price(self):
        self.create_event(
            name='Comedy Show',
            category='COMEDY',
            price=Decimal('200.00')
        )

        response = self.client.get(
            self.list_url,
            {'ordering': 'price'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        results = response.data['data']['results']
        prices = [Decimal(str(event['price'])) for event in results]

        self.assertEqual(prices, sorted(prices))

    def test_event_pagination(self):
        response = self.client.get(
            self.list_url,
            {'limit': 1}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_count', response.data['data'])
        self.assertIn('total_pages', response.data['data'])
        self.assertIn('current_page', response.data['data'])
        self.assertEqual(len(response.data['data']['results']), 1)

    def test_event_create_success(self):
        self.client.force_authenticate(user=self.admin)

        payload = {
            'name': 'Tech Conference',
            'description': 'Technology conference',
            'duration': '02:00:00',
            'city': 'Kochi',
            'venue': 'Convention Center',
            'category': 'CONFERENCE',
            'date': timezone.now().date().isoformat(),
            'price': '750.00',
            'total_seats': 200
        }

        response = self.client.post(
            self.list_url,
            payload,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['success'])

        event = Event.objects.get(name='Tech Conference')

        self.assertEqual(event.created_by, self.admin)
        self.assertEqual(event.total_seats, 200)
        self.assertEqual(event.available_seats, 200)

    def test_event_create_by_normal_user(self):
        self.client.force_authenticate(user=self.user)

        payload = {
            'name': 'Tech Conference',
            'description': 'Technology conference',
            'duration': '02:00:00',
            'city': 'Kochi',
            'venue': 'Convention Center',
            'category': 'CONFERENCE',
            'date': timezone.now().date().isoformat(),
            'price': '750.00',
            'total_seats': 200
        }

        response = self.client.post(
            self.list_url,
            payload,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_event_create_invalid_data(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.list_url,
            {'name': ''},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_event_update_success(self):
        self.client.force_authenticate(user=self.admin)

        url = reverse(
            'event-delete-update',
            kwargs={'pk': self.event.pk}
        )

        response = self.client.patch(
            url,
            {'name': 'Updated Music Festival'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])

        self.event.refresh_from_db()

        self.assertEqual(self.event.name, 'Updated Music Festival')
    
    def test_event_put_update_success(self):
        self.client.force_authenticate(user=self.admin)

        url = reverse(
            'event-delete-update',
            kwargs={'pk': self.event.pk}
        )

        payload = {
            'name': 'Updated Festival',
            'description': 'Updated description',
            'duration': '03:00:00',
            'city': 'Kochi',
            'venue': 'New Stadium',
            'category': 'CONCERT',
            'date': timezone.now().date().isoformat(),
            'price': '600.00'
        }

        response = self.client.put(
            url,
            payload,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_event_update_by_normal_user(self):
        self.client.force_authenticate(user=self.user)

        url = reverse(
            'event-delete-update',
            kwargs={'pk': self.event.pk}
        )

        response = self.client.patch(
            url,
            {'name': 'Unauthorized Update'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_event_update_invalid_id(self):
        self.client.force_authenticate(user=self.admin)

        import uuid

        url = reverse(
            'event-delete-update',
            kwargs={'pk': uuid.uuid4()}
        )

        response = self.client.patch(
            url,
            {'name': 'Updated Event'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_event_delete_success(self):
        self.client.force_authenticate(user=self.admin)

        url = reverse(
            'event-delete-update',
            kwargs={'pk': self.event.pk}
        )

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])

        self.assertFalse(
            Event.objects.filter(pk=self.event.pk).exists()
        )

    def test_event_delete_by_normal_user(self):
        self.client.force_authenticate(user=self.user)

        url = reverse(
            'event-delete-update',
            kwargs={'pk': self.event.pk}
        )

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_add_seats_success(self):
        self.client.force_authenticate(user=self.admin)

        url = reverse(
            'event-add-seat',
            kwargs={'pk': self.event.pk}
        )

        response = self.client.post(
            url,
            {'seats': 50},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])

        self.event.refresh_from_db()

        self.assertEqual(self.event.total_seats, 150)
        self.assertEqual(self.event.available_seats, 150)

    def test_add_zero_seats(self):
        self.client.force_authenticate(user=self.admin)

        url = reverse(
            'event-add-seat',
            kwargs={'pk': self.event.pk}
        )

        response = self.client.post(
            url,
            {'seats': 0},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_add_negative_seats(self):
        self.client.force_authenticate(user=self.admin)
        self.admin.refresh_from_db()

        url = reverse(
            'event-add-seat',
            kwargs={'pk': self.event.pk}
        )

        response = self.client.post(
            url,
            {'seats': -5},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_add_seats_invalid_event(self):
        import uuid

        self.client.force_authenticate(user=self.admin)

        url = reverse(
            'event-add-seat',
            kwargs={'pk': uuid.uuid4()}
        )

        response = self.client.post(
            url,
            {'seats': 10},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_add_seats_by_normal_user(self):
        self.client.force_authenticate(user=self.user)

        url = reverse(
            'event-add-seat',
            kwargs={'pk': self.event.pk}
        )

        response = self.client.post(
            url,
            {'seats': 10},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)