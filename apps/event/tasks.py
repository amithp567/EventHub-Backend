from celery import shared_task
from django.utils import timezone

from apps.event.models import Event


@shared_task
def complete_expired_events():

    updated_count = Event.objects.filter(
        date__lte=timezone.now(),
        status="OPEN"
    ).update(
        status="CLOSED"
    )

    return updated_count