"""
Condition serializers.
"""

from rest_framework import serializers
from .models import Condition


class ConditionSerializer(serializers.ModelSerializer):
    """
    Condition serializer.
    """
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    
    class Meta:
        model = Condition
        fields = [
            'id',
            'fhir_id',
            'patient',
            'patient_name',
            'code_system',
            'code_value',
            'code_display',
            'clinical_status',
            'verification_status',
            'category',
            'severity',
            'onset_datetime',
            'abatement_datetime',
            'recorded_date',
            'is_lung_cancer',
            'cancer_stage',
            'histology_type',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'fhir_id', 'created_at', 'updated_at']
