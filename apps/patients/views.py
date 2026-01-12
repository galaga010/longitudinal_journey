"""
Patient views and API endpoints.
"""

from django.db.models import Q
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny  # Temporarily allow any for testing
from django_filters.rest_framework import DjangoFilterBackend

from .models import Patient
from .serializers import (
    PatientListSerializer,
    PatientDetailSerializer,
    PatientSearchSerializer
)
from .filters import PatientFilter


class PatientViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing patient data.
    
    list: Get list of patients with optional filtering
    retrieve: Get detailed patient information
    ldct_eligible: Get patients meeting LDCT screening criteria
    lung_cancer_patients: Get patients with lung cancer diagnosis
    timeline: Get patient clinical timeline
    """
    
    queryset = Patient.objects.all()
    permission_classes = [AllowAny]  # Temporarily allow any for testing
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = PatientFilter
    search_fields = ['name_given', 'name_family', 'identifier_mrn']
    ordering_fields = ['name_family', 'birth_date', 'pack_years', 'created_at']
    ordering = ['name_family', 'name_given']
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return PatientDetailSerializer
        return PatientListSerializer
    
    @action(detail=False, methods=['get'])
    def ldct_eligible(self, request):
        """
        Get patients meeting LDCT screening criteria.
        """
        patients = self.get_queryset().filter(ldct_eligible=True)
        
        serializer = self.get_serializer(patients, many=True)
        return Response({
            'count': patients.count(),
            'results': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def lung_cancer_patients(self, request):
        """
        Get all patients with lung cancer diagnosis.
        """
        patients = self.get_queryset().filter(has_lung_cancer=True)
        
        serializer = self.get_serializer(patients, many=True)
        return Response({
            'count': patients.count(),
            'results': serializer.data
        })
    
    @action(detail=True, methods=['get'])
    def timeline(self, request, pk=None):
        """
        Get clinical timeline for a patient.
        """
        patient = self.get_object()
        
        timeline_events = []
        
        # Add conditions
        for condition in patient.conditions.all():
            timeline_events.append({
                'date': condition.onset_datetime.isoformat() if condition.onset_datetime else None,
                'type': 'condition',
                'description': condition.code_display,
                'status': condition.clinical_status,
                'details': {
                    'code': condition.code_value,
                    'severity': condition.severity,
                }
            })
        
        # Add observations
        for observation in patient.observations.all():
            timeline_events.append({
                'date': observation.effective_datetime.isoformat() if observation.effective_datetime else None,
                'type': 'observation',
                'description': observation.code_display,
                'value': observation.get_display_value(),
                'details': {
                    'code': observation.code_value,
                    'is_ldct': observation.is_ldct_result,
                }
            })
        
        # Add procedures
        for procedure in patient.procedures.all():
            timeline_events.append({
                'date': procedure.performed_datetime.isoformat() if procedure.performed_datetime else None,
                'type': 'procedure',
                'description': procedure.code_display,
                'status': procedure.status,
                'details': {
                    'code': procedure.code_value,
                }
            })
        
        # Sort by date (handle None dates)
        timeline_events.sort(key=lambda x: x['date'] if x['date'] else '', reverse=True)
        
        return Response({
            'patient_id': str(patient.id),
            'patient_name': patient.get_full_name(),
            'event_count': len(timeline_events),
            'timeline': timeline_events
        })
    
    @action(detail=False, methods=['post'])
    def search(self, request):
        """
        Advanced patient search with multiple criteria.
        """
        search_serializer = PatientSearchSerializer(data=request.data)
        
        if not search_serializer.is_valid():
            return Response(
                search_serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        params = search_serializer.validated_data
        queryset = self.get_queryset()
        
        # Apply filters
        if params.get('query'):
            query = params['query']
            queryset = queryset.filter(
                Q(name_given__icontains=query) |
                Q(name_family__icontains=query) |
                Q(identifier_mrn__icontains=query)
            )
        
        if params.get('smoking_status'):
            queryset = queryset.filter(smoking_status=params['smoking_status'])
        
        if params.get('min_pack_years') is not None:
            queryset = queryset.filter(pack_years__gte=params['min_pack_years'])
        
        if params.get('max_pack_years') is not None:
            queryset = queryset.filter(pack_years__lte=params['max_pack_years'])
        
        if params.get('gender'):
            queryset = queryset.filter(gender=params['gender'])
        
        if params.get('state'):
            queryset = queryset.filter(address_state__iexact=params['state'])
        
        if params.get('has_lung_cancer'):
            queryset = queryset.filter(has_lung_cancer=True)
        
        if params.get('ldct_eligible'):
            queryset = queryset.filter(ldct_eligible=True)
        
        if params.get('in_clinical_trial'):
            queryset = queryset.filter(in_clinical_trial=True)
        
        serializer = self.get_serializer(queryset, many=True)
        
        return Response({
            'count': len(serializer.data),
            'results': serializer.data
        })
