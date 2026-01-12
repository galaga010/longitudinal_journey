"""
Condition views.
"""

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend

from .models import Condition
from .serializers import ConditionSerializer


class ConditionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing condition data.
    """
    queryset = Condition.objects.select_related('patient').all()
    serializer_class = ConditionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'clinical_status',
        'verification_status',
        'is_lung_cancer',
        'cancer_stage',
    ]
    
    @action(detail=False, methods=['get'])
    def lung_cancer(self, request):
        """Get all lung cancer conditions."""
        conditions = self.get_queryset().filter(is_lung_cancer=True)
        serializer = self.get_serializer(conditions, many=True)
        return Response({
            'count': conditions.count(),
            'results': serializer.data
        })
