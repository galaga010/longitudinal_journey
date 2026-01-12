"""
Patient serializers for REST API.
"""

from rest_framework import serializers
from .models import Patient, PatientNote, SmokingStatus, Gender


class PatientListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for patient lists.
    """
    age = serializers.SerializerMethodField()
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Patient
        fields = [
            'id',
            'identifier_mrn',
            'full_name',
            'age',
            'gender',
            'smoking_status',
            'pack_years',
            'has_lung_cancer',
            'ldct_eligible',
            'address_state',
            'deceased_boolean',
        ]
    
    def get_age(self, obj):
        return obj.calculate_age()
    
    def get_full_name(self, obj):
        return obj.get_full_name()


class PatientDetailSerializer(serializers.ModelSerializer):
    """
    Comprehensive serializer for patient details.
    """
    age = serializers.SerializerMethodField()
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Patient
        fields = [
            'id',
            'fhir_id',
            'identifier_mrn',
            'name_given',
            'name_family',
            'name_middle',
            'full_name',
            'birth_date',
            'age',
            'gender',
            'marital_status',
            'address_city',
            'address_state',
            'address_postal_code',
            'smoking_status',
            'pack_years',
            'smoking_start_date',
            'smoking_quit_date',
            'cigarettes_per_day',
            'has_lung_cancer',
            'cancer_stage',
            'cancer_histology',
            'ldct_eligible',
            'ldct_last_date',
            'lung_rads_category',
            'deceased_boolean',
            'deceased_datetime',
            'source_dataset',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'fhir_id',
            'created_at',
            'updated_at',
        ]
    
    def get_age(self, obj):
        return obj.calculate_age()
    
    def get_full_name(self, obj):
        return obj.get_full_name()


class PatientSearchSerializer(serializers.Serializer):
    """
    Serializer for patient search parameters.
    """
    query = serializers.CharField(required=False, allow_blank=True)
    smoking_status = serializers.ChoiceField(
        choices=SmokingStatus.choices,
        required=False
    )
    min_pack_years = serializers.DecimalField(
        max_digits=5,
        decimal_places=1,
        required=False,
        min_value=0
    )
    max_pack_years = serializers.DecimalField(
        max_digits=5,
        decimal_places=1,
        required=False,
        max_value=999.9
    )
    min_age = serializers.IntegerField(required=False, min_value=0)
    max_age = serializers.IntegerField(required=False, max_value=120)
    gender = serializers.ChoiceField(
        choices=Gender.choices,
        required=False
    )
    state = serializers.CharField(required=False, max_length=50)
    has_lung_cancer = serializers.BooleanField(required=False)
    ldct_eligible = serializers.BooleanField(required=False)
    in_clinical_trial = serializers.BooleanField(required=False)


class PatientNoteSerializer(serializers.ModelSerializer):
    """
    Serializer for patient notes.
    """
    
    class Meta:
        model = PatientNote
        fields = [
            'id',
            'patient',
            'note_type',
            'note_date',
            'note_text',
            'author_name',
            'author_role',
            'encounter_id',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']
