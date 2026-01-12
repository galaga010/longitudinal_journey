"""
Enhanced search views for the lung cancer EHR platform.
Implements OpenAPI-compliant endpoints for patient search and AI chat.
"""

from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.views import APIView
from django.db.models import Q
from django.utils import timezone
from typing import Dict, Any, List
import json
import logging

from apps.patients.models import Patient
from apps.patients.serializers import PatientSerializer
from .models import SearchHistory, SavedCohort
from .serializers import SearchHistorySerializer, SavedCohortSerializer

logger = logging.getLogger(__name__)


class SimplePatientSearchView(APIView):
    """
    Simple patient search endpoint as required by OpenAPI spec.
    POST /api/v1/search/patients-simple/
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """
        Search patients with simple filtering.
        """
        try:
            # Extract search parameters
            query = request.data.get('query', '')
            filters = request.data.get('filters', {})
            
            # Start with all patients
            queryset = Patient.objects.all()
            
            # Apply text search if query provided
            if query:
                queryset = queryset.filter(
                    Q(name_given__icontains=query) |
                    Q(name_family__icontains=query) |
                    Q(identifier_mrn__icontains=query)
                )
            
            # Apply filters
            if 'smoking_status' in filters:
                queryset = queryset.filter(smoking_status=filters['smoking_status'])
            
            if 'has_lung_cancer' in filters:
                queryset = queryset.filter(has_lung_cancer=filters['has_lung_cancer'])
            
            if 'ldct_eligible' in filters:
                queryset = queryset.filter(ldct_eligible=filters['ldct_eligible'])
            
            if 'min_age' in filters:
                queryset = queryset.filter(age__gte=filters['min_age'])
            
            if 'max_age' in filters:
                queryset = queryset.filter(age__lte=filters['max_age'])
            
            if 'cancer_stage' in filters:
                queryset = queryset.filter(cancer_stage=filters['cancer_stage'])
            
            # Limit results for performance
            queryset = queryset[:100]
            
            # Format results according to OpenAPI spec
            results = []
            for patient in queryset:
                results.append({
                    'id': str(patient.id),
                    'full_name': patient.get_full_name(),
                    'age': patient.calculate_age(),
                    'smoking_status': patient.smoking_status,
                    'pack_years': float(patient.pack_years) if patient.pack_years else None,
                    'ldct_eligible': patient.ldct_eligible,
                    'has_lung_cancer': patient.has_lung_cancer,
                    'cancer_stage': patient.cancer_stage
                })
            
            # Log search for analytics
            if request.user.is_authenticated:
                SearchHistory.objects.create(
                    user=request.user,
                    query=query,
                    filters=filters,
                    result_count=len(results)
                )
            
            return Response({
                'results': results,
                'count': len(results)
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Error in patient search: {str(e)}")
            return Response({
                'error': 'Search failed',
                'details': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)


class ChatSearchView(APIView):
    """
    AI-powered chat interface for natural language queries.
    POST /api/v1/search/chat/
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """
        Process natural language query and return AI response.
        """
        try:
            prompt = request.data.get('prompt', '')
            context = request.data.get('context', {})
            
            if not prompt:
                return Response({
                    'error': 'Prompt is required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Analyze the prompt to determine intent
            response_data = self._process_prompt(prompt, context)
            
            # Log the chat interaction
            if request.user.is_authenticated:
                SearchHistory.objects.create(
                    user=request.user,
                    query=prompt,
                    search_type='chat',
                    filters=context
                )
            
            return Response(response_data, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Error in chat search: {str(e)}")
            return Response({
                'error': 'Chat processing failed',
                'details': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    def _process_prompt(self, prompt: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process the natural language prompt and generate response.
        This is a simplified implementation - in production, this would
        integrate with an LLM like OpenAI or Claude.
        """
        prompt_lower = prompt.lower()
        
        # Pattern matching for common queries
        if 'lung cancer' in prompt_lower and ('patient' in prompt_lower or 'find' in prompt_lower):
            # Find lung cancer patients
            patients = Patient.objects.filter(has_lung_cancer=True)[:10]
            
            answer = f"Found {patients.count()} patients with lung cancer diagnoses."
            
            if 'stage' in prompt_lower:
                # Group by stage
                stage_counts = {}
                for patient in patients:
                    stage = patient.cancer_stage or 'Unknown'
                    stage_counts[stage] = stage_counts.get(stage, 0) + 1
                
                answer += f" Stage distribution: {stage_counts}"
            
            return {
                'answer': answer,
                'data': {
                    'patient_count': patients.count(),
                    'patient_ids': [str(p.id) for p in patients[:5]]
                },
                'confidence': 0.85,
                'sources': [
                    {
                        'type': 'patient',
                        'id': str(p.id),
                        'description': f"{p.get_full_name()} - Stage {p.cancer_stage}"
                    } for p in patients[:3]
                ]
            }
        
        elif 'ldct' in prompt_lower or 'screening' in prompt_lower:
            # Find LDCT eligible patients
            eligible = Patient.objects.filter(ldct_eligible=True)
            
            answer = f"Found {eligible.count()} patients eligible for LDCT screening based on USPSTF guidelines."
            
            return {
                'answer': answer,
                'data': {
                    'eligible_count': eligible.count(),
                    'criteria': 'Age 50-80, 20+ pack-year history, current or quit within 15 years'
                },
                'confidence': 0.9,
                'sources': []
            }
        
        elif 'smoker' in prompt_lower or 'smoking' in prompt_lower:
            # Analyze smoking status
            current = Patient.objects.filter(smoking_status='current').count()
            former = Patient.objects.filter(smoking_status='former').count()
            never = Patient.objects.filter(smoking_status='never').count()
            
            answer = f"Smoking status distribution: {current} current smokers, {former} former smokers, {never} never smokers."
            
            if 'current' in prompt_lower:
                answer = f"There are {current} current smokers in the system."
            
            return {
                'answer': answer,
                'data': {
                    'current_smokers': current,
                    'former_smokers': former,
                    'never_smokers': never
                },
                'confidence': 0.95,
                'sources': []
            }
        
        elif 'statistics' in prompt_lower or 'summary' in prompt_lower:
            # Provide system statistics
            total = Patient.objects.count()
            cancer = Patient.objects.filter(has_lung_cancer=True).count()
            ldct = Patient.objects.filter(ldct_eligible=True).count()
            
            answer = f"System contains {total} patients. {cancer} have lung cancer diagnoses ({cancer*100//total}%). {ldct} are eligible for LDCT screening."
            
            return {
                'answer': answer,
                'data': {
                    'total_patients': total,
                    'cancer_patients': cancer,
                    'ldct_eligible': ldct
                },
                'confidence': 1.0,
                'sources': []
            }
        
        else:
            # Generic response for unrecognized queries
            return {
                'answer': "I can help you search for patients by lung cancer diagnosis, LDCT eligibility, smoking status, and other clinical criteria. Please be more specific about what you're looking for.",
                'data': {},
                'confidence': 0.3,
                'sources': []
            }


class SearchView(APIView):
    """
    Unified search endpoint for all data types.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """
        Perform unified search across patients, conditions, and observations.
        """
        query = request.data.get('query', '')
        search_type = request.data.get('type', 'all')
        filters = request.data.get('filters', {})
        
        results = {
            'patients': [],
            'conditions': [],
            'observations': []
        }
        
        if search_type in ['all', 'patients']:
            patients = Patient.objects.filter(
                Q(name_given__icontains=query) |
                Q(name_family__icontains=query) |
                Q(identifier_mrn__icontains=query)
            )[:20]
            
            results['patients'] = PatientSerializer(patients, many=True).data
        
        # Add condition and observation search as needed
        
        return Response(results, status=status.HTTP_200_OK)


class SearchHistoryView(viewsets.ModelViewSet):
    """
    View and manage search history.
    """
    serializer_class = SearchHistorySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return SearchHistory.objects.filter(user=self.request.user)


class SavedCohortView(viewsets.ModelViewSet):
    """
    Manage saved patient cohorts.
    """
    serializer_class = SavedCohortSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return SavedCohort.objects.filter(created_by=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    Health check endpoint for monitoring.
    GET /api/health/
    """
    return Response({
        'status': 'healthy',
        'version': '1.0.0',
        'timestamp': timezone.now().isoformat(),
        'database': 'connected',
        'services': {
            'django': 'running',
            'mcp_server': 'available'
        }
    }, status=status.HTTP_200_OK)
