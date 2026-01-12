"""
Observation and Procedure serializers.
"""

from rest_framework import serializers

from apps.observations.models import Observation
from apps.procedures.models import Procedure
from apps.patients.models import Patient
from apps.search.models import SearchHistory


class ObservationSerializer(serializers.ModelSerializer):
    """Standard observation serializer."""
    
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    is_suspicious_nodule = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Observation
        fields = [
            'id', 'fhir_id', 'patient', 'patient_name', 'encounter_id',
            'code_system', 'code_value', 'code_display',
            'status',
            'value_quantity', 'value_unit', 'value_string', 'value_codeable_concept',
            'effective_datetime', 'issued',
            'is_ldct_result', 'lung_rads_category', 'nodule_size_mm',
            'interpretation', 'is_suspicious_nodule',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ProcedureSerializer(serializers.ModelSerializer):
    """Standard procedure serializer."""
    
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    
    class Meta:
        model = Procedure
        fields = [
            'id', 'fhir_id', 'patient', 'patient_name',
            'code_system', 'code_value', 'code_display',
            'status', 'performed_datetime',
            'is_lung_procedure', 'procedure_type',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class PatientSerializer(serializers.ModelSerializer):
    """Serializer for patient summary and detail views."""

    full_name = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()

    class Meta:
        model = Patient
        fields = [
            'id', 'fhir_id', 'full_name',
            'birth_date', 'gender', 'race', 'ethnicity',
            'smoking_status', 'pack_years',
            'ldct_eligible', 'ldct_last_date', 'lung_rads_category',
            'has_lung_cancer', 'cancer_stage', 'cancer_histology',
            'in_clinical_trial',
            'source_dataset', 'data_quality_score', 'data_completeness',
            'created_at', 'updated_at',
            'age',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_full_name(self, obj):
        return obj.get_full_name()

    def get_age(self, obj):
        return obj.calculate_age()

class SearchQuerySerializer(serializers.Serializer):
    """Serializer for search queries."""
    
    query = serializers.CharField(required=False, allow_blank=True, help_text="Natural language query")
    filters = serializers.DictField(required=False, help_text="Structured filters")
    
    def validate(self, attrs):
        if not attrs.get('query') and not attrs.get('filters'):
            raise serializers.ValidationError("Either 'query' or 'filters' must be provided.")
        return attrs


class SearchHistorySerializer(serializers.ModelSerializer):
    """Serializer for search history."""
    
    class Meta:
        model = SearchHistory
        fields = [
            'id', 'query_text', 'query_type', 'parameters',
            'result_count', 'execution_time_ms', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']