from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
    GenericAPIView
)
from apps.common.permissions import(
    IsAdmin
)
from rest_framework.permissions import AllowAny
from .models import Event
from .serializers import (
    EventListSerializer,
    EventCreateSerializer,
    EventUpdateSerializer,
    EventAddSeatSerializer
)
from apps.common.paginations import EventPagination
from django_filters.rest_framework import DjangoFilterBackend
from .filters import EventFilter
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.exceptions import NotFound
from apps.common.responses import api_response
from django.db.models import ExpressionWrapper, F, DateTimeField
from django.utils import timezone
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser



class EventListCreateView(ListCreateAPIView):
    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]
    pagination_class = EventPagination
    filter_backends = [
        DjangoFilterBackend,
        OrderingFilter,
        SearchFilter
    ]

    filterset_class = EventFilter

    search_fields = [
        'name',
        'category',
        'city',
        'price',
        'date',
        'venue'
    ]

    ordering_fields = ['date', 'price']
    ordering = ['-date']


    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdmin()]
        return [AllowAny()]

    def get_queryset(self):
        return Event.objects.annotate(
            end_time=ExpressionWrapper(
                F('date') + F('duration'),
                output_field=DateTimeField()
            )
        ).filter(
            end_time__gt=timezone.now()
        )

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return EventCreateSerializer
        return EventListSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        serializer.save(
            created_by=request.user,
            available_seats=serializer.validated_data['total_seats']
        )

        return api_response(
            message='Event created successfully.',
            data=serializer.data,
            status_code=201
        )


class EventUpdateDeleteView(RetrieveUpdateDestroyAPIView):
    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]
    permission_classes = [IsAdmin]
    queryset = Event.objects.all()
    serializer_class = EventUpdateSerializer

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()

        serializer = self.get_serializer(
            instance,
            data=request.data,
            partial=partial
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return api_response(
            message='Event updated successfully.',
            data=serializer.data
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()

        return api_response(
            message='Event deleted successfully.'
        )


class EventAddSeatView(GenericAPIView):
    serializer_class = EventAddSeatSerializer
    permission_classes = [IsAdmin]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        event = Event.objects.filter(
            id=self.kwargs['pk']
        ).first()

        if event is None:
            raise NotFound('Invalid event.')

        seats = serializer.validated_data['seats']

        event.total_seats += seats
        event.available_seats += seats

        event.save(
            update_fields=['total_seats', 'available_seats']
        )

        return api_response(
            message=f'{seats} Seats added successfully.'
        )
        