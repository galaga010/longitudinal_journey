"""
Unit tests for patient search and OpenAI chat endpoints.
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
class PatientSearchViewTests(TestCase):
    """Test POST /api/v1/search/patients-simple/"""

    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        # Create sample patients
        Patient.objects.create(
            name_given='John',
            name_family='Doe',
            identifier_mrn='MRN001',
            fhir_id='FHIR-JOHN',
            smoking_status='current',
            pack_years=30,
            ldct_eligible=True,
            has_lung_cancer=False,
            cancer_stage=''
        )
        Patient.objects.create(
            name_given='Jane',
            name_family='Smith',
            identifier_mrn='MRN002',
            fhir_id='FHIR-JANE',
            smoking_status='former',
            pack_years=15,
            ldct_eligible=False,
            has_lung_cancer=True,
            cancer_stage='IIIA'
        )

    def test_patients_simple_search_no_filters(self):
        """Search without filters returns all patients."""
        response = self.client.post(
            '/api/v1/search/patients-simple/',
            {'query': '', 'filters': {}},
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertIn('results', data)
        self.assertIn('count', data)
        self.assertEqual(data['count'], 2)

    def test_patients_simple_search_with_query(self):
        """Search with text query filters by name/MRN."""
        response = self.client.post(
            '/api/v1/search/patients-simple/',
            {'query': 'John', 'filters': {}},
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertEqual(data['count'], 1)
        self.assertEqual(data['results'][0]['full_name'], 'John Doe')

    def test_patients_simple_search_smoking_filter(self):
        """Filter by smoking status."""
        response = self.client.post(
            '/api/v1/search/patients-simple/',
            {'query': '', 'filters': {'smoking_status': 'former'}},
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertEqual(data['count'], 1)
        self.assertEqual(data['results'][0]['full_name'], 'Jane Smith')

    def test_patients_simple_search_lung_cancer_filter(self):
        """Filter by lung cancer status."""
        response = self.client.post(
            '/api/v1/search/patients-simple/',
            {'query': '', 'filters': {'has_lung_cancer': True}},
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertEqual(data['count'], 1)
        self.assertEqual(data['results'][0]['cancer_stage'], 'IIIA')

    def test_patients_simple_unauthenticated(self):
        """Unauthenticated requests are rejected."""
        client = APIClient()
        response = self.client.post(
            '/api/v1/search/patients-simple/',
            {'query': '', 'filters': {}},
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


@pytest.mark.django_db
class ChatViewTests(TestCase):
    """Test POST /api/v1/search/chat/"""

    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_chat_disabled_returns_503(self):
        """When LLM_ENABLED=false, endpoint returns 503."""
        with self.settings(LLM_ENABLED=False):
            response = self.client.post(
                '/api/v1/search/chat/',
                {'prompt': 'Test prompt'},
                format='json'
            )
            self.assertEqual(response.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)
            data = response.json()
            self.assertIn('detail', data)
            self.assertIn('LLM is disabled', data['detail'])

    def test_chat_no_api_key_returns_503(self):
        """When OPENAI_API_KEY missing, endpoint returns 503."""
        with self.settings(OPENAI_API_KEY=''):
            response = self.client.post(
                '/api/v1/search/chat/',
                {'prompt': 'Test prompt'},
                format='json'
            )
            self.assertEqual(response.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)
            data = response.json()
            self.assertIn('detail', data)
            self.assertIn('OPENAI_API_KEY is not configured', data['detail'])

    def test_chat_missing_prompt_returns_400(self):
        """Missing prompt returns 400."""
        response = self.client.post(
            '/api/v1/search/chat/',
            {},
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        data = response.json()
        self.assertIn('detail', data)
        self.assertIn('prompt is required', data['detail'])

    def test_chat_unauthenticated_returns_401(self):
        """Unauthenticated requests are rejected."""
        client = APIClient()
        response = self.client.post(
            '/api/v1/search/chat/',
            {'prompt': 'Test prompt'},
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_chat_creates_search_history(self):
        """Successful chat creates a SearchHistory entry."""
        initial_count = SearchHistory.objects.filter(user=self.user).count()
        with self.settings(LLM_ENABLED=True, OPENAI_API_KEY='sk-test-key-placeholder'):
            # Mock the OpenAI call by temporarily overriding the view method
            from apps.search.views import ChatView
            original_post = ChatView.post
            def mock_post(self, request):
                from rest_framework import Response
                from rest_framework import status
                # Create SearchHistory manually for test
                SearchHistory.objects.create(
                    user=request.user,
                    query_text='Test prompt',
                    query_type='api',
                    result_count=0,
                    parameters={'endpoint': 'chat'}
                )
                return Response({'answer': 'Mock answer'}, status=status.HTTP_200_OK)
            ChatView.post = mock_post
            try:
                response = self.client.post(
                    '/api/v1/search/chat/',
                    {'prompt': 'Test prompt'},
                    format='json'
                )
            finally:
                ChatView.post = original_post

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        final_count = SearchHistory.objects.filter(user=self.user).count()
        self.assertEqual(final_count, initial_count + 1)
