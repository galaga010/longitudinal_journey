"""
User admin configuration.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, AuditLog, Session


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = [
        'email', 'first_name', 'last_name', 'role', 
        'organization', 'is_active', 'last_activity'
    ]
    list_filter = ['role', 'is_active', 'is_verified', 'organization']
    search_fields = ['email', 'first_name', 'last_name', 'organization']
    ordering = ['email']
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {
            'fields': ('first_name', 'last_name', 'title', 'phone')
        }),
        ('Organization', {
            'fields': ('organization', 'department')
        }),
        ('Permissions', {
            'fields': (
                'role', 'is_active', 'is_staff', 'is_superuser', 'is_verified',
                'can_export_data', 'can_view_pii', 'can_modify_data', 'can_access_genomic_data'
            )
        }),
        ('Data Access', {
            'fields': ('allowed_datasets', 'max_records_per_query')
        }),
        ('Important dates', {
            'fields': ('created_at', 'last_activity', 'password_changed_at')
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2'),
        }),
    )
    
    readonly_fields = ['created_at', 'last_activity']


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'user', 'action', 'resource_type', 'resource_id']
    list_filter = ['action', 'resource_type']
    search_fields = ['user__email', 'resource_id']
    date_hierarchy = 'timestamp'
    readonly_fields = ['id', 'timestamp']


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'ip_address', 'created_at', 'last_activity', 'is_active']
    list_filter = ['is_active']
    search_fields = ['user__email', 'ip_address']
    date_hierarchy = 'created_at'
