from celery import shared_task
from django.utils import timezone

from apps.booking.models import Booking, BookingStatus


@shared_task
def complete_expired_bookings():

    updated_count = Booking.objects.filter(
        event__date__lte=timezone.now()
    ).exclude(
        status__in=[
            BookingStatus.COMPLETED,
            BookingStatus.CANCELLED
        ]
    ).update(
        status=BookingStatus.COMPLETED
    )

    return updated_count