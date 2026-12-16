from django.db import models
import uuid
from apps.authentication.models import User
from apps.event.models import Event
from django.core.validators import MinValueValidator
import secrets


class BookingStatus(models.TextChoices):

    CANCELLED = 'CANCELLED', 'Cancelled'
    CONFIRMED = 'CONFIRMED', 'Confirmed'
    COMPLETED = 'COMPLETED', 'Completed'


def generate_booking_code():
    digits = 4

    while True:
        max_number = 10 ** digits

        code = f"BKN{secrets.randbelow(max_number):0{digits}d}"

        if not Event.objects.filter(code=code).exists():
            return code

        if digits < 10:
            digits += 1


class Booking(models.Model):

    id = models.UUIDField(
        primary_key=True,
        editable=False,
        default=uuid.uuid4
    )

    code = models.CharField(
        max_length=20,
        unique=True,
        editable=False,
        default=generate_booking_code
    )

    event = models.ForeignKey(
        Event,
        on_delete=models.PROTECT,
        related_name='bookings'
    )

    user = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='bookings'
    )

    status = models.CharField(
        max_length=100,
        choices=BookingStatus.choices,
        default=BookingStatus.CONFIRMED
    )

    seats = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return self.code


