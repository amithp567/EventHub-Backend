from celery import shared_task
from django.db.models import F, ExpressionWrapper, DateTimeField
from django.utils import timezone

from .models import Booking


@shared_task
def complete_expired_bookings():

    current_time = timezone.now()

    event_end_time = ExpressionWrapper(
        F("event__date") + F("event__duration"),
        output_field=DateTimeField()
    )

    updated_count = Booking.objects.annotate(
        event_end_time=event_end_time
    ).filter(
        event_end_time__lte=current_time
    ).exclude(
        status__in=[
            "COMPLETED",
            "CANCELLED"
        ]
    ).update(
        status="COMPLETED"
    )

    return updated_count