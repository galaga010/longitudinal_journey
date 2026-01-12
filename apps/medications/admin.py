"""
Medication admin configuration.
"""

from django.contrib import admin
from .models import Medication


@admin.register(Medication)
class MedicationAdmin(admin.ModelAdmin):
    list_display = [
        'code_display', 'patient', 'status', 
        'is_chemotherapy', 'is_immunotherapy', 'start_date'
    ]
    list_filter = ['status', 'is_chemotherapy', 'is_immunotherapy']
    search_fields = [
        'code_display', 'code_value',
        'patient__name_given', 'patient__name_family'
    ]
    date_hierarchy = 'start_date'
