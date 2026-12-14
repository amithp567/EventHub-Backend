from django.urls import path
from .views import (
    BookingView,
    ListBookingView,
    BookingCancelView
)

urlpatterns = [
    path('events/<uuid:pk>/book/', BookingView.as_view(), name='booking'),
    path('book/me/', ListBookingView.as_view(), name='list-my-booking'),
    path('book/<uuid:pk>/cancel/', BookingCancelView.as_view(), name='booking-cancel')
]   