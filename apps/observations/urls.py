"""
Observation URL configuration.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ObservationViewSet

router = DefaultRouter()
router.register(r'', ObservationViewSet, basename='observation')

urlpatterns = [
    path('', include(router.urls)),
]
