"""
pytest configuration and fixtures for the test suite.
Ensures Django is configured before importing models.
"""

import pytest
import os
import sys

# Ensure Django settings are available early
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.test')

# Configure Django before any model imports
import django
from django.conf import settings

if not settings.configured:
    django.setup()

import pytest
from django.contrib.auth import get_user_model
from apps.patients.models import Patient

User = get_user_model()


@pytest.fixture
def user(db):
    """Return a test user instance."""
    return User.objects.create_user(
        email='test@example.com',
        password='testpass123'
    )


@pytest.fixture
def patient(db):
    """Return a sample patient instance."""
    return Patient.objects.create(
        name_given='Test',
        name_family='Patient',
        identifier_mrn='MRN_TEST',
        fhir_id='FHIR-TEST',
        smoking_status='never',
        pack_years=0,
        ldct_eligible=False,
        has_lung_cancer=False,
        cancer_stage=''
    )
