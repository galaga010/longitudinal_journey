"""
Unit tests for data models.

REQ-TRACE: Support basic test cases
ISTQB-ALIGN: Component testing
"""

import pytest
from datetime import date, timedelta
from decimal import Decimal

from apps.patients.models import Patient
from apps.conditions.models import Condition


@pytest.mark.django_db
class TestPatientModel:
    """Tests for Patient model."""
    
    def test_create_patient(self, sample_patient):
        """Test basic patient creation."""
        assert sample_patient.id is not None
        assert sample_patient.fhir_id == 'urn:uuid:test-patient-001'
        assert sample_patient.name_given == 'John'
        assert sample_patient.name_family == 'Doe'
    
    def test_full_name_property(self, sample_patient):
        """Test full_name computed property."""
        assert sample_patient.full_name == 'John Doe'
    
    def test_age_property(self, sample_patient):
        """Test age computation."""
        assert sample_patient.age == 65
    
    def test_is_high_risk_smoker_true(self, high_risk_patient):
        """Test high-risk smoker identification for qualifying patient."""
        assert high_risk_patient.is_high_risk_smoker is True
    
    def test_is_high_risk_smoker_never_smoker(self, db):
        """Test high-risk smoker is False for never smokers."""
        patient = Patient.objects.create(
            fhir_id='urn:uuid:never-smoker',
            birth_date=date.today() - timedelta(days=60*365),
            gender='male',
            smoking_status='never'
        )
        assert patient.is_high_risk_smoker is False
    
    def test_is_high_risk_smoker_young_patient(self, db):
        """Test high-risk smoker is False for young patients."""
        patient = Patient.objects.create(
            fhir_id='urn:uuid:young-smoker',
            birth_date=date.today() - timedelta(days=40*365),  # 40 years old
            gender='male',
            smoking_status='current',
            pack_years=Decimal('30.0')
        )
        assert patient.is_high_risk_smoker is False
    
    def test_is_high_risk_smoker_low_pack_years(self, db):
        """Test high-risk smoker is False for low pack-years."""
        patient = Patient.objects.create(
            fhir_id='urn:uuid:low-pack-years',
            birth_date=date.today() - timedelta(days=60*365),
            gender='male',
            smoking_status='current',
            pack_years=Decimal('15.0')  # Below 20 threshold
        )
        assert patient.is_high_risk_smoker is False
    
    def test_to_fhir_dict(self, sample_patient):
        """Test FHIR dictionary conversion."""
        fhir_dict = sample_patient.to_fhir_dict()
        
        assert fhir_dict['resourceType'] == 'Patient'
        assert fhir_dict['id'] == sample_patient.fhir_id
        assert fhir_dict['gender'] == 'male'
        assert fhir_dict['birthDate'] == sample_patient.birth_date.isoformat()


@pytest.mark.django_db
class TestConditionModel:
    """Tests for Condition model."""
    
    def test_create_condition(self, lung_cancer_condition):
        """Test basic condition creation."""
        assert lung_cancer_condition.id is not None
        assert lung_cancer_condition.is_lung_cancer is True
        assert lung_cancer_condition.cancer_stage == 'IIA'
    
    def test_lung_cancer_auto_detection(self, sample_patient):
        """Test that lung cancer is auto-detected from SNOMED codes."""
        condition = Condition.objects.create(
            fhir_id='urn:uuid:auto-detect-lc',
            patient=sample_patient,
            code_system='http://snomed.info/sct',
            code_value='254637007',  # NSCLC code
            code_display='Non-small cell lung cancer',
            clinical_status='active'
        )
        assert condition.is_lung_cancer is True
    
    def test_non_lung_cancer_condition(self, sample_patient):
        """Test that non-lung conditions are not flagged."""
        condition = Condition.objects.create(
            fhir_id='urn:uuid:other-condition',
            patient=sample_patient,
            code_system='http://snomed.info/sct',
            code_value='38341003',  # Hypertension code
            code_display='Hypertension',
            clinical_status='active'
        )
        assert condition.is_lung_cancer is False
    
    def test_condition_to_fhir_dict(self, lung_cancer_condition):
        """Test FHIR dictionary conversion."""
        fhir_dict = lung_cancer_condition.to_fhir_dict()
        
        assert fhir_dict['resourceType'] == 'Condition'
        assert fhir_dict['code']['coding'][0]['code'] == '254637007'
        assert 'subject' in fhir_dict


@pytest.mark.django_db
class TestObservationModel:
    """Tests for Observation model."""
    
    def test_ldct_observation(self, ldct_observation):
        """Test LDCT observation creation."""
        assert ldct_observation.is_ldct_result is True
        assert ldct_observation.lung_rads_category == '2'
    
    def test_is_suspicious_nodule_true(self, high_risk_patient):
        """Test suspicious nodule detection for high Lung-RADS."""
        from apps.observations.models import Observation
        
        obs = Observation.objects.create(
            fhir_id='urn:uuid:suspicious-ldct',
            patient=high_risk_patient,
            code_system='http://loinc.org',
            code_value='24357-6',
            code_display='CT Chest',
            is_ldct_result=True,
            lung_rads_category='4A',
            nodule_size_mm=Decimal('12.5')
        )
        assert obs.is_suspicious_nodule is True
    
    def test_is_suspicious_nodule_false(self, ldct_observation):
        """Test non-suspicious Lung-RADS category."""
        assert ldct_observation.is_suspicious_nodule is False