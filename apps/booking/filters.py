from django_filters import rest_framework as filters
from .models import Booking


class BookingFilter(filters.FilterSet):

    status = filters.CharFilter(
        field_name='status',
        lookup_expr='exact'
    )

    class Meta:
        model = Booking
        fields = ['status']