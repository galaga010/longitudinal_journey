"""
Observation views.
"""

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend

from .models import Observation
from .serializers import ObservationSerializer


class ObservationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing observation data.
    """
    queryset = Observation.objects.select_related('patient').all()
    serializer_class = ObservationSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'status',
        'is_ldct_result',
        'lung_rads_category',
    ]
    
    @action(detail=False, methods=['get'])
    def ldct_results(self, request):
        """Get all LDCT screening results."""
        observations = self.get_queryset().filter(is_ldct_result=True)
        serializer = self.get_serializer(observations, many=True)
        return Response({
            'count': observations.count(),
            'results': serializer.data
        })
