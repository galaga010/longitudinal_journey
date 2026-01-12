"""
URL configuration for search app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    SearchView,
    SimplePatientSearchView,
    ChatSearchView,
    SearchHistoryView,
    SavedCohortView,
    health_check
)

router = DefaultRouter()
router.register(r'history', SearchHistoryView, basename='search-history')
router.register(r'cohorts', SavedCohortView, basename='saved-cohort')

app_name = 'search'

urlpatterns = [
    # Required by OpenAPI spec
    path('patients-simple/', SimplePatientSearchView.as_view(), name='patients-simple'),
    path('chat/', ChatSearchView.as_view(), name='chat'),
    
    # Additional search endpoints
    path('', SearchView.as_view(), name='search'),
    
    # Health check
    path('health/', health_check, name='health'),
    
    # ViewSets
    path('', include(router.urls)),
]
