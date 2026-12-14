from rest_framework.generics import (
    GenericAPIView,
    ListAPIView
)
from apps.common.permissions import (
    IsAdmin,
    IsUser
)
from .serializers import (
    BookingSerializer,
    ListBookingSerializer
)
from django.shortcuts import get_object_or_404
from apps.event.models import Event
from apps.booking.models import Booking
from apps.common.responses import api_response
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from rest_framework.exceptions import (
    ValidationError, 
    PermissionDenied
)
from .models import Status
from .filters import BookingFilter
from rest_framework.filters import (
    OrderingFilter
)
from django_filters.rest_framework import DjangoFilterBackend
from apps.common.paginations import BookingPagination
from django.db.models import Case, When, Value, IntegerField


class BookingView(GenericAPIView):
    permission_classes = [IsAdmin | IsUser]
    serializer_class = BookingSerializer
    
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        event = get_object_or_404(
            Event,
            id=self.kwargs['pk']
        )

        serializer = self.get_serializer(
            data=request.data,
            context={'event': event}
        )

        serializer.is_valid(raise_exception=True)

        seats = serializer.validated_data['seats']
        total_amount = event.price * seats

        updated = Event.objects.filter(
            id=event.id,
            available_seats__gte=seats
        ).update(
            available_seats=F('available_seats') - seats
        )

        if not updated:
            return api_response(
                message='Not enough seats available.',
                status_code=400
            )

        Booking.objects.create(
            event=event,
            user=request.user,
            seats=seats,
            total_amount=total_amount
        )

        return api_response(
            message=f'{seats} seats booked successfully.'
        )


class ListBookingView(ListAPIView):
    permission_classes = [IsAdmin | IsUser]
    serializer_class = ListBookingSerializer
    pagination_class = BookingPagination
    filter_backends = [
        DjangoFilterBackend,
        OrderingFilter
    ]
    filterset_class = BookingFilter
    ordering_fields = [
        'created_at'
    ]

    def get_queryset(self):
        return Booking.objects.filter(
            user=self.request.user
        ).select_related(
            'user',
            'event'
        ).order_by(
            Case(
                When(Status=Status.CONFIRMED, then=Value(1)),
                When(Status=Status.COMPLETED, then=Value(2)),
                When(Status=Status.CANCELLED, then=Value(3)),
                output_field=IntegerField()
            ),
            '-created_at'
        )


class BookingCancelView(GenericAPIView):
    permission_classes = [IsAdmin | IsUser]

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        booking = get_object_or_404(
            Booking,
            id=self.kwargs['pk']
        )

        if booking.user != request.user:
            raise PermissionDenied(
                'You cannot cancel another user\'s booking.'
            )

        if booking.status == Status.CANCELLED:
            raise ValidationError(
                'This booking is already cancelled.'
            )

        event = booking.event

        if timezone.now() >= event.date:
            raise ValidationError(
                'This event has already ended.'
            )

        booking.status = Status.CANCELLED
        booking.save(update_fields=['status'])

        event.available_seats = F('available_seats') + booking.seats
        event.save(update_fields=['available_seats'])

        return api_response(
            message='Booking cancelled successfully.'
        )


