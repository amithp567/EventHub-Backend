from django.urls import path
from .views import(
    EventListCreateView,
    EventUpdateDeleteView,
    EventAddSeatView
)

urlpatterns = [
    path('events/', EventListCreateView.as_view(), name='events-list-create'),
    path('events/<uuid:pk>/', EventUpdateDeleteView.as_view(), name='event-delete-update'),
    path('events/<uuid:pk>/add-seats/', EventAddSeatView.as_view(), name='event-add-seat')
]