from rest_framework import serializers
from django.utils import timezone
from apps.event.serializers import EventCreateSerializer
from .models import Booking

class BookingSerializer(serializers.Serializer):
    seats = serializers.IntegerField(min_value=1)

    def validate(self, attrs):
        seats = attrs['seats']
        event = self.context['event']

        if event.available_seats < seats:
            raise serializers.ValidationError(
                'Not enough seats available.'
            )

        event_end = (
            event.date + event.duration
        )

        if timezone.now() > event_end:
            raise serializers.ValidationError(
                'This event has already ended.'
            )

        return attrs


class ListBookingSerializer(serializers.ModelSerializer):
    event = EventCreateSerializer()
    class Meta:
        model = Booking
        fields = [
            'id',
            'code',
            'status',
            'total_amount',
            'event',
            'seats'
        ]
