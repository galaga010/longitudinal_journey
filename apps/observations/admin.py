"""
Observation admin configuration.
"""

from django.contrib import admin
from .models import Observation


@admin.register(Observation)
class ObservationAdmin(admin.ModelAdmin):
    list_display = [
        'code_display', 'patient', 'get_display_value', 
        'category', 'is_ldct_result', 'lung_rads_category', 
        'effective_datetime'
    ]
    list_filter = [
        'status', 'category', 'is_ldct_result', 
        'lung_rads_category', 'is_vital_sign', 'is_lab_result',
        'is_biomarker', 'is_genetic_test'
    ]
    search_fields = [
        'code_display', 'code_value', 
        'patient__name_given', 'patient__name_family'
    ]
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'effective_datetime'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'fhir_id', 'patient', 'encounter_id')
        }),
        ('Status & Category', {
            'fields': ('status', 'category')
        }),
        ('Coding', {
            'fields': ('code_system', 'code_value', 'code_display', 'loinc_codes', 'snomed_codes')
        }),
        ('Values', {
            'fields': (
                'value_quantity', 'value_unit', 'value_comparator',
                'value_string', 'value_codeable_concept', 'value_boolean',
                'value_low', 'value_high'
            )
        }),
        ('Reference Ranges', {
            'fields': (
                'reference_range_low', 'reference_range_high', 
                'reference_range_text', 'interpretation_code', 'interpretation_text'
            )
        }),
        ('LDCT Specific', {
            'fields': (
                'is_ldct_result', 'lung_rads_category', 'nodule_count',
                'largest_nodule_size_mm', 'nodule_location', 'nodule_characteristics'
            )
        }),
        ('Timing', {
            'fields': ('effective_datetime', 'issued')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at')
        }),
    )
