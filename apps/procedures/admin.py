"""
Procedure admin configuration.
"""

from django.contrib import admin
from .models import Procedure


@admin.register(Procedure)
class ProcedureAdmin(admin.ModelAdmin):
    list_display = [
        'code_display', 'patient', 'status', 
        'is_lung_procedure', 'performed_datetime'
    ]
    list_filter = ['status', 'is_lung_procedure']
    search_fields = [
        'code_display', 'code_value',
        'patient__name_given', 'patient__name_family'
    ]
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'performed_datetime'
