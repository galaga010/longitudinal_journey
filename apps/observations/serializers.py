"""
Observation serializers.
"""

from rest_framework import serializers
from .models import Observation


class ObservationSerializer(serializers.ModelSerializer):
    """
    Observation serializer.
    """
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    
    class Meta:
        model = Observation
        fields = [
            'id',
            'fhir_id',
            'patient',
            'patient_name',
            'encounter_id',
            'code_system',
            'code_value',
            'code_display',
            'status',
            'value_quantity',
            'value_unit',
            'value_string',
            'value_codeable_concept',
            'effective_datetime',
            'issued',
            'is_ldct_result',
            'lung_rads_category',
            'nodule_size_mm',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'fhir_id', 'created_at', 'updated_at']
