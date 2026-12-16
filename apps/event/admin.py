
from django.contrib import admin
from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'code',
        'category',
        'city',
        'date',
        'price',
        'available_seats',
        'total_seats',
        'created_by',
    )

    list_display_links = ('id', 'name')

    list_filter = (
        'category',
        'city',
        'date',
    )

    search_fields = (
        'name',
        'code',
        'city',
        'venue',
        'created_by__email',
    )

    ordering = ('-created_at',)

    readonly_fields = (
        'id',
        'created_at',
        'updated_at',
        'deleted_at'
    )

    date_hierarchy = 'date'

    fieldsets = (
        ('Event Information', {
            'fields': (
                'id',
                'created_by',
                'duration',
                'name',
                'description',
                'poster',
                'category',
                'status',
                'is_deleted'
            )
        }),

        ('Venue Details', {
            'fields': (
                'city',
                'venue',
                'date',
            )
        }),

        ('Pricing & Capacity', {
            'fields': (
                'price',
                'total_seats',
                'available_seats',
            )
        }),

        ('Timestamps', {
            'fields': (
                'created_at',
                'updated_at',
                'deleted_at'
            )
        }),
    )

    list_per_page = 25
