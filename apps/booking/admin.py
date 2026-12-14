from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'code',
        'event',
        'user',
        'status',
        'seats',
        'total_amount',
        'created_at',
    )

    list_display_links = ('id', 'code')

    list_filter = (
        'status',
        'created_at',
        'event',
    )

    search_fields = (
        'code',
        'user__email',
        'event__name',
    )

    ordering = ('-created_at',)

    readonly_fields = (
        'id',
        'created_at',
        'updated_at',
    )

    fieldsets = (
        ('Booking Information', {
            'fields': (
                'id',
                'user',
                'event',
                'status',
            )
        }),

        ('Booking Details', {
            'fields': (
                'seats',
                'total_amount',
            )
        }),

        ('Timestamps', {
            'fields': (
                'created_at',
                'updated_at',
            )
        }),
    )

    list_per_page = 25