"""
Integration tests for API endpoints.

REQ-TRACE: Support basic test cases
ISTQB-ALIGN: Integration testing
"""

import pytest
from rest_framework import status


@pytest.mark.django_db
class TestPatientAPI:
    """Tests for Patient API endpoints."""
    
    def test_list_patients_unauthenticated(self, api_client):
        """Test that unauthenticated requests are rejected."""
        response = api_client.get('/api/v1/patients/')
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_list_patients_authenticated(self, authenticated_client, sample_patient):
        """Test listing patients as authenticated user."""
        response = authenticated_client.get('/api/v1/patients/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['count'] >= 1
    
    def test_get_patient_detail(self, authenticated_client, sample_patient):
        """Test getting patient details."""
        response = authenticated_client.get(f'/api/v1/patients/{sample_patient.id}/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name_given'] == 'John'
        assert response.data['smoking_status'] == 'current'
    
    def test_filter_by_smoking_status(self, authenticated_client, multiple_patients):
        """Test filtering patients by smoking status."""
        response = authenticated_client.get('/api/v1/patients/', {'smoking_status': 'current'})
        assert response.status_code == status.HTTP_200_OK
        
        # All returned patients should be current smokers
        for patient in response.data['results']:
            assert patient['smoking_status'] == 'current'
    
    def test_filter_high_risk_only(self, authenticated_client, multiple_patients):
        """Test filtering for high-risk patients only."""
        response = authenticated_client.get('/api/v1/patients/', {'high_risk_only': 'true'})
        assert response.status_code == status.HTTP_200_OK
        
        # All returned patients should be high risk
        for patient in response.data['results']:
            assert patient['is_high_risk_smoker'] is True
    
    def test_high_risk_smokers_endpoint(self, authenticated_client, high_risk_patient, sample_patient):
        """Test the high_risk_smokers action endpoint."""
        response = authenticated_client.get('/api/v1/patients/high_risk_smokers/')
        assert response.status_code == status.HTTP_200_OK
    
    def test_patient_timeline(self, authenticated_client, sample_patient, lung_cancer_condition):
        """Test getting patient timeline."""
        response = authenticated_client.get(f'/api/v1/patients/{sample_patient.id}/timeline/')
        assert response.status_code == status.HTTP_200_OK
        assert 'timeline' in response.data
        assert len(response.data['timeline']) >= 1


@pytest.mark.django_db
class TestConditionAPI:
    """Tests for Condition API endpoints."""
    
    def test_list_conditions(self, authenticated_client, lung_cancer_condition):
        """Test listing conditions."""
        response = authenticated_client.get('/api/v1/conditions/')
        assert response.status_code == status.HTTP_200_OK
    
    def test_lung_cancer_endpoint(self, authenticated_client, lung_cancer_condition):
        """Test the lung_cancer action endpoint."""
        response = authenticated_client.get('/api/v1/conditions/lung_cancer/')
        assert response.status_code == status.HTTP_200_OK
        
        # All returned conditions should be lung cancer
        for condition in response.data['results']:
            assert condition['is_lung_cancer'] is True
    
    def test_condition_statistics(self, authenticated_client, lung_cancer_condition):
        """Test the statistics endpoint."""
        response = authenticated_client.get('/api/v1/conditions/statistics/')
        assert response.status_code == status.HTTP_200_OK
        assert 'total_conditions' in response.data
        assert 'lung_cancer_conditions' in response.data


@pytest.mark.django_db
class TestSearchAPI:
    """Tests for Search API endpoints."""
    
    def test_search_natural_language(self, authenticated_client, multiple_patients):
        """Test natural language search."""
        response = authenticated_client.post('/api/v1/search/', {
            'query': 'smoker California'
        })
        assert response.status_code == status.HTTP_200_OK
        assert 'results' in response.data
        assert 'search_id' in response.data
    
    def test_search_structured(self, authenticated_client, multiple_patients):
        """Test structured search with filters."""
        response = authenticated_client.post('/api/v1/search/', {
            'filters': {
                'smoking_status': 'current',
                'min_pack_years': 20
            }
        })
        assert response.status_code == status.HTTP_200_OK
        assert 'results' in response.data
    
    def test_search_history(self, authenticated_client, multiple_patients):
        """Test that search history is recorded."""
        # Perform a search
        authenticated_client.post('/api/v1/search/', {'query': 'test search'})
        
        # Check history
        response = authenticated_client.get('/api/v1/search/history/')
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) >= 1
    
    def test_save_result(self, authenticated_client, sample_patient):
        """Test saving search results."""
        # First perform a search
        search_response = authenticated_client.post('/api/v1/search/', {
            'query': 'Massachusetts'
        })
        
        # Save the result
        response = authenticated_client.post('/api/v1/search/saved/', {
            'name': 'Massachusetts Patients',
            'description': 'Patients in Massachusetts',
            'patient_ids': [str(sample_patient.id)]
        })
        assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.django_db
class TestUserAPI:
    """Tests for User API endpoints."""
    
    def test_register_user(self, api_client):
        """Test user registration."""
        response = api_client.post('/api/v1/users/register/', {
            'email': 'newuser@example.com',
            'password': 'securepassword123',
            'password_confirm': 'securepassword123',
            'name': 'New User'
        })
        assert response.status_code == status.HTTP_201_CREATED
    
    def test_login(self, api_client, user):
        """Test user login."""
        response = api_client.post('/api/v1/users/login/', {
            'email': 'test@example.com',
            'password': 'testpassword123'
        })
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data
    
    def test_get_current_user(self, authenticated_client, user):
        """Test getting current user profile."""
        response = authenticated_client.get('/api/v1/users/me/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == user.email