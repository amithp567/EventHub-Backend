from django.db.models import Q
from django_filters import rest_framework as filters
from .models import Event


class EventFilter(filters.FilterSet):

    category = filters.CharFilter(
        field_name='category',
        lookup_expr='exact'
    )

    start_date = filters.DateFilter(
        field_name='date',
        lookup_expr='gte'
    )

    end_date = filters.DateFilter(
        field_name='date',
        lookup_expr='lte'
    )
    
    class Meta:
        model = Event
        fields = []