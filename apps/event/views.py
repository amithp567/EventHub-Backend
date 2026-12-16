from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
    GenericAPIView
)
from apps.common.permissions import(
    IsAdmin
)
from rest_framework.permissions import AllowAny
from .models import (
    Event,
    EventStatus
)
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
from rest_framework.exceptions import (
    NotFound,
    ValidationError
)
from apps.common.responses import api_response
from django.utils import timezone
from rest_framework.parsers import (
    MultiPartParser, 
    FormParser, 
    JSONParser
)
import logging
logger = logging.getLogger('event_management')
from django.core.cache import cache
from rest_framework.response import Response
from .cache import invalidate_event_cache, get_event_cache_version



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
        'venue',
        'status'
    ]

    ordering_fields = ['date', 'price']
    ordering = ['-date']


    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdmin()]
        return [AllowAny()]

    def get_queryset(self):
        events = self.request.query_params.get('events')

        if events == 'all':
            return Event.objects.filter(
                is_deleted=False
            ).order_by('-date')
        
        return Event.objects.filter(
            status=EventStatus.OPEN,
            is_deleted=False
        ).order_by('-date')
    

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return EventCreateSerializer
        return EventListSerializer

    def list(self, request, *args, **kwargs):

        version = get_event_cache_version()
        cache_key = f'event_list:v{version}:{request.get_full_path()}'
        cache_data = cache.get(cache_key)

        if cache_data is not None:
            return Response(data=cache_data)
        
        response =  super().list(request, *args, **kwargs)

        if response.status_code == 200:
            cache.set(cache_key, response.data, timeout=300)
        return response

    def create(self, request, *args, **kwargs):
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)

            event = serializer.save(
                created_by=request.user,
                available_seats=serializer.validated_data['total_seats']
            )

        except Exception:
            logger.exception(
                "Event creation failed. User: %s",
                request.user.id
            )
            raise

        logger.info(
            "Event created successfully. Event: %s, Name: %s, User: %s",
            event.id,
            event.name,
            request.user.id
        )
        invalidate_event_cache()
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

        if instance.is_deleted or instance.status == EventStatus.CLOSED:
            raise ValidationError(
                "Deleted or closed events cannot be modified."
            )

        try:
            serializer = self.get_serializer(
                instance,
                data=request.data,
                partial=partial
            )

            serializer.is_valid(raise_exception=True)
            serializer.save()

        except Exception:
            logger.exception(
                "Event update failed. Event: %s, User: %s",
                instance.id,
                request.user.id
            )
            raise

        logger.info(
            "Event updated successfully. Event: %s, User: %s",
            instance.id,
            request.user.id
        )
        invalidate_event_cache()
        return api_response(
            message='Event updated successfully.',
            data=serializer.data
        )


    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()

        try:
            instance.is_deleted = True
            instance.deleted_at = timezone.localtime()
            instance.status = EventStatus.CLOSED

            instance.save(
                update_fields=['deleted_at', 'is_deleted', 'status']
            )

        except Exception:
            logger.exception(
                "Event deletion failed. Event: %s, User: %s",
                instance.id,
                request.user.id
            )
            raise

        logger.info(
            "Event deleted successfully. Event: %s, User: %s",
            instance.id,
            request.user.id
        )
        invalidate_event_cache()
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

        if event.is_deleted or event.status == EventStatus.CLOSED:
            raise ValidationError(
                "Deleted or closed events cannot be modified."
            )

        seats = serializer.validated_data['seats']

        event.total_seats += seats
        event.available_seats += seats

        event.save(
            update_fields=['total_seats', 'available_seats']
        )

        invalidate_event_cache()
        return api_response(
            message=f'{seats} Seats added successfully.'
        )
        