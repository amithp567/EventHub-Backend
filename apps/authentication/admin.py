from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    list_display = (
        'id',
        'full_name',
        'email',
        'role',
    )

    list_display_links = ('id', 'email')

    list_filter = ('role',)

    search_fields = (
        'email',
        'full_name',
        'id',
    )

    ordering = ('-date_joined',)

    readonly_fields = (
        'id',
        'last_login',
        'date_joined',
    )

    fieldsets = (
        ('User Information', {
            'fields': (
                'id',
                'full_name',
                'email',
                'role',
                'google_id'
            )
        }),
        ('Authentication', {
            'fields': ('password',)
        }),
        ('Permissions', {
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
                'groups',
                'user_permissions',
            )
        }),
        ('Important Dates', {
            'fields': (
                'last_login',
                'date_joined',
            )
        }),
    )

    add_fieldsets = (
        ('Create User', {
            'classes': ('wide',),
            'fields': (
                'email',
                'full_name',
                'role',
                'password1',
                'password2',
            ),
        }),
    )
