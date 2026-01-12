"""
Condition admin configuration.
"""

from django.contrib import admin
from .models import Condition, ConditionStage


@admin.register(Condition)
class ConditionAdmin(admin.ModelAdmin):
    list_display = [
        'code_display', 'patient', 'clinical_status', 
        'is_lung_cancer', 'cancer_stage', 'recorded_date'
    ]
    list_filter = [
        'clinical_status', 'verification_status', 
        'is_lung_cancer', 'cancer_stage', 'is_copd'
    ]
    search_fields = [
        'code_display', 'code_value', 
        'patient__name_given', 'patient__name_family'
    ]
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'recorded_date'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'fhir_id', 'patient')
        }),
        ('Coding', {
            'fields': ('code_system', 'code_value', 'code_display', 'icd10_codes', 'snomed_codes')
        }),
        ('Status', {
            'fields': ('clinical_status', 'verification_status', 'severity')
        }),
        ('Timing', {
            'fields': ('onset_datetime', 'onset_age', 'abatement_datetime', 'recorded_date')
        }),
        ('Lung Cancer Details', {
            'fields': (
                'is_lung_cancer', 'is_primary_cancer', 'is_metastasis',
                'cancer_stage', 'tnm_t', 'tnm_n', 'tnm_m',
                'histology_type', 'grade'
            )
        }),
        ('Genetic Markers', {
            'fields': (
                'egfr_mutation', 'alk_rearrangement', 'ros1_rearrangement',
                'pdl1_expression', 'kras_mutation'
            )
        }),
        ('Related Conditions', {
            'fields': ('is_copd', 'is_emphysema', 'is_pneumonia', 'is_pulmonary_nodule')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(ConditionStage)
class ConditionStageAdmin(admin.ModelAdmin):
    list_display = ['condition', 'stage', 'assessment_date']
    list_filter = ['stage']
    date_hierarchy = 'assessment_date'
