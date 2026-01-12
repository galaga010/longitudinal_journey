"""
Integration tests for key workflows: login → search → chat → history.
Covers database interactions and end-to-end API usage.
"""

import pytest
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from apps.patients.models import Patient
from apps.search.models import SearchHistory

User = get_user_model()


@pytest.mark.django_db
class IntegrationWorkflowTests(TestCase):
    """End-to-end workflow tests using DRF test client."""

    def setUp(self):
        self.user = User.objects.create_user(
            email='integration@example.com',
            password='intpass123'
        )
        self.client = APIClient()

        # Seed minimal test data
        Patient.objects.create(
            name_given='IntA',
            name_family='User',
            identifier_mrn='INT001',
            fhir_id='FHIR-INTA',
            smoking_status='current',
            pack_years=40,
            ldct_eligible=True,
            has_lung_cancer=False,
            cancer_stage=''
        )
        Patient.objects.create(
            name_given='IntB',
            name_family='User',
            identifier_mrn='INT002',
            fhir_id='FHIR-INTB',
            smoking_status='former',
            pack_years=20,
            ldct_eligible=False,
            has_lung_cancer=True,
            cancer_stage='IIIB'
        )

    def test_login_and_search_workflow(self):
        """Login → get token → search patients → results."""
        # 1. Login to get JWT token
        response = self.client.post('/api/token/', {
            'email': 'integration@example.com',
            'password': 'intpass123'
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        token = response.json()['access']

        # 2. Use token to search
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        response = self.client.post('/api/v1/search/patients-simple/', {
            'query': '',
            'filters': {'smoking_status': 'current'}
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertEqual(data['count'], 1)
        self.assertEqual(data['results'][0]['full_name'], 'IntA User')

    def test_search_and_chat_workflow(self):
        """Search → chat → history recorded."""
        # Authenticate
        response = self.client.post('/api/token/', {
            'email': 'integration@example.com',
            'password': 'intpass123'
        }, format='json')
        token = response.json()['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        # Perform a search to create history
        self.client.post('/api/v1/search/patients-simple/', {
            'query': 'IntB',
            'filters': {}
        }, format='json')

        # Perform a chat (with LLM disabled to avoid external calls)
        with self.settings(LLM_ENABLED=False):
            response = self.client.post('/api/v1/search/chat/', {
                'prompt': 'How many patients have lung cancer?'
            }, format='json')
            self.assertEqual(response.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)

        # Verify SearchHistory entries were created
        entries = SearchHistory.objects.filter(user=self.user).order_by('-created_at')
        self.assertGreaterEqual(entries.count(), 2)  # one from search, one from chat attempt
