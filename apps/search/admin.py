"""
Search admin configuration.
"""

from django.contrib import admin
from .models import SearchHistory, SavedCohort, QueryTemplate


@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'query_type', 'result_count', 
        'execution_time_ms', 'created_at'
    ]
    list_filter = ['query_type', 'is_successful']
    search_fields = ['user__email', 'query_text']
    date_hierarchy = 'created_at'
    readonly_fields = ['id', 'created_at']


@admin.register(SavedCohort)
class SavedCohortAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'user', 'patient_count', 
        'is_public', 'created_at'
    ]
    list_filter = ['is_public', 'is_active']
    search_fields = ['name', 'user__email']
    date_hierarchy = 'created_at'
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(QueryTemplate)
class QueryTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'query_type', 'is_public', 'usage_count']
    list_filter = ['category', 'query_type', 'is_public']
    search_fields = ['name', 'description']
