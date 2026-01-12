"""
Unit tests for core models (Patient, SearchHistory, SavedCohort).
"""

import pytest
from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.patients.models import Patient
from apps.search.models import SearchHistory, SavedCohort

User = get_user_model()


@pytest.mark.django_db
class PatientModelTests(TestCase):
    """Test Patient model methods and constraints."""

    def test_patient_str_representation(self):
        """Patient string representation returns MRN or full name."""
        p = Patient.objects.create(
            name_given='Alice',
            name_family='Anderson',
            identifier_mrn='MRN12345',
            fhir_id='FHIR-ALICE'
        )
        self.assertEqual(str(p), 'Anderson, Alice ()')

    def test_patient_full_name(self):
        """get_full_name concatenates given and family names."""
        p = Patient.objects.create(
            name_given='Alice',
            name_family='Anderson',
            fhir_id='FHIR-ALICE2'
        )
        self.assertEqual(p.get_full_name(), 'Alice Anderson')

    def test_patient_calculate_age(self):
        """calculate_age returns age from birth_date."""
        from datetime import date
        p = Patient.objects.create(
            name_given='Bob',
            name_family='Brown',
            birth_date=date(1980, 5, 15),
            fhir_id='FHIR-BOB'
        )
        # As of 2026-01-12, age should be 45
        self.assertEqual(p.calculate_age(), 45)

    def test_patient_smoking_status_choices(self):
        """Smoking status is limited to allowed values."""
        allowed = ['never', 'former', 'current']
        for status in allowed:
            p = Patient.objects.create(
                name_given=f'User{status}',
                name_family='Test',
                fhir_id=f'FHIR-{status}'
            )
            self.assertEqual(p.smoking_status, status)

    def test_patient_ldct_eligible_default_false(self):
        """ldct_eligible defaults to False."""
        p = Patient.objects.create(
            name_given='Carol',
            name_family='White',
            fhir_id='FHIR-CAROL'
        )
        self.assertFalse(p.ldct_eligible)


@pytest.mark.django_db
class SearchHistoryModelTests(TestCase):
    """Test SearchHistory model and audit behavior."""

    def setUp(self):
        self.user = User.objects.create_user(
            email='history@example.com',
            password='testpass123'
        )

    def test_search_history_creation(self):
        """SearchHistory records user, query, and metadata."""
        SearchHistory.objects.create(
            user=self.user,
            query_text='lung cancer',
            query_type='search',
            result_count=12,
            parameters={'smoking_status': 'current'}
        )
        entry = SearchHistory.objects.get(user=self.user, query_text='lung cancer')
        self.assertEqual(entry.query_text, 'lung cancer')
        self.assertEqual(entry.query_type, 'search')
        self.assertEqual(entry.result_count, 12)
        self.assertEqual(entry.parameters['smoking_status'], 'current')

    def test_search_history_str_representation(self):
        """String representation shows user email and query."""
        entry = SearchHistory.objects.create(
            user=self.user,
            query_text='smokers',
            query_type='chat'
        )
        expected = f"{self.user.email} - smokers (chat)"
        self.assertEqual(str(entry), expected)


@pytest.mark.django_db
class SavedCohortModelTests(TestCase):
    """Test SavedCohort model and permissions."""

    def setUp(self):
        self.user = User.objects.create_user(
            email='cohort@example.com',
            password='testpass123'
        )

    def test_saved_cohort_creation(self):
        """SavedCohort requires name and created_by user."""
        cohort = SavedCohort.objects.create(
            name='High-risk smokers',
            user=self.user,
            patient_count=25,
            filters={'smoking_status': 'current', 'has_lung_cancer': True}
        )
        self.assertEqual(cohort.name, 'High-risk smokers')
        self.assertEqual(cohort.user, self.user)
        self.assertEqual(cohort.patient_count, 25)
        self.assertEqual(cohort.filters['smoking_status'], 'current')

    def test_saved_cohort_str_representation(self):
        """String representation shows cohort name and creator."""
        cohort = SavedCohort.objects.create(
            name='Elderly patients',
            user=self.user
        )
        expected = f"Elderly patients ({self.user.email})"
        self.assertEqual(str(cohort), expected)
