from django.db import models
import uuid
from apps.authentication.models import User
from datetime import timedelta
import secrets

class EventStatus(models.TextChoices):
    OPEN = "OPEN", "Open"
    CLOSED = "CLOSED", "Closed"


class Category(models.TextChoices):

    CONCERT = 'CONCERT', 'Concert'
    CONFERENCE = 'CONFERENCE', 'Conference'
    SPORTS = 'SPORTS', 'Sports'
    MOVIE = 'MOVIE', 'Movie'
    WORKSHOP = 'WORKSHOP', 'Workshop'
    SEMINAR = 'SEMINAR', 'Seminar'
    EXHIBITION = 'EXHIBITION', 'Exhibition'
    COMEDY = 'COMEDY', 'Comedy Show'
    TECHNOLOGY = 'TECHNOLOGY', 'Technology'
    OTHER = 'OTHER', 'Other'


def generate_event_code():
    digits = 4

    while True:
        max_number = 10 ** digits

        code = f"EVT{secrets.randbelow(max_number):0{digits}d}"

        if not Event.objects.filter(code=code).exists():
            return code

        if digits < 10:
            digits += 1


class Event(models.Model):

    id = models.UUIDField(
        primary_key=True,
        editable=False,
        default=uuid.uuid4
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='events'
    )

    code = models.CharField(
        max_length=100,
        unique=True,
        editable=False,
        default=generate_event_code
    )

    name = models.CharField(
        max_length=300
    )

    status = models.CharField(
        max_length=10,
        choices=EventStatus.choices,
        default=EventStatus.OPEN
    )

    description = models.TextField(
        null=True,
        blank=True
    )

    duration = models.DurationField(default=timedelta(hours=1))

    poster = models.ImageField(
        upload_to='event-posters/', 
        null=True, 
        blank=True
    )

    city = models.CharField(max_length=100)

    venue = models.CharField(
        max_length=300
    )

    category = models.CharField(
        max_length=50,
        choices=Category.choices
    )

    date = models.DateTimeField()

    price = models.PositiveIntegerField()

    available_seats = models.PositiveIntegerField()

    total_seats = models.PositiveIntegerField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(available_seats__lte=models.F('total_seats')),
                name='available_seats_lte_total_seats'
            )
        ]

    def __str__(self):
        return self.code


