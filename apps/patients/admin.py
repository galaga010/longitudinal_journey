"""
Patient admin configuration.
"""

from django.contrib import admin
from .models import Patient, PatientNote


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = [
        'get_full_name', 'birth_date', 'gender', 'smoking_status', 
        'pack_years', 'has_lung_cancer', 'ldct_eligible', 'created_at'
    ]
    list_filter = [
        'gender', 'smoking_status', 'has_lung_cancer', 
        'ldct_eligible', 'deceased_boolean', 'source_dataset'
    ]
    search_fields = ['name_given', 'name_family', 'identifier_mrn', 'fhir_id']
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Identifiers', {
            'fields': ('id', 'fhir_id', 'identifier_mrn', 'identifier_ssn_last4')
        }),
        ('Name', {
            'fields': ('name_prefix', 'name_given', 'name_middle', 'name_family', 'name_suffix')
        }),
        ('Demographics', {
            'fields': ('birth_date', 'gender', 'race', 'ethnicity', 'marital_status')
        }),
        ('Address', {
            'fields': (
                'address_line1', 'address_line2', 'address_city', 
                'address_state', 'address_postal_code', 'address_country'
            )
        }),
        ('Contact', {
            'fields': ('phone_home', 'phone_mobile', 'email')
        }),
        ('Smoking History', {
            'fields': (
                'smoking_status', 'pack_years', 'smoking_start_date', 
                'smoking_quit_date', 'cigarettes_per_day'
            )
        }),
        ('Risk Factors', {
            'fields': (
                'family_history_lung_cancer', 'occupational_exposure',
                'radon_exposure', 'asbestos_exposure', 'copd_diagnosis'
            )
        }),
        ('Screening', {
            'fields': (
                'ldct_eligible', 'ldct_last_date', 'lung_rads_category'
            )
        }),
        ('Cancer Status', {
            'fields': (
                'has_lung_cancer', 'cancer_stage', 'cancer_histology', 
                'cancer_diagnosis_date'
            )
        }),
        ('Clinical Trial', {
            'fields': ('in_clinical_trial', 'clinical_trial_ids')
        }),
        ('Status', {
            'fields': ('deceased_boolean', 'deceased_datetime')
        }),
        ('Data Quality', {
            'fields': ('source_dataset', 'data_quality_score', 'data_completeness')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at', 'last_encounter_date')
        }),
    )


@admin.register(PatientNote)
class PatientNoteAdmin(admin.ModelAdmin):
    list_display = ['patient', 'note_type', 'note_date', 'author_name']
    list_filter = ['note_type']
    search_fields = ['patient__name_family', 'note_text']
    date_hierarchy = 'note_date'
