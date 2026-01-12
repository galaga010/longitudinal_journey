"""
URL configuration for lung cancer EHR platform.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

@api_view(['POST'])
@permission_classes([AllowAny])
def custom_token_obtain(request):
    """
    Custom token obtain view that accepts email/password as per OpenAPI spec.
    """
    # Map email to username for SimpleJWT
    if 'email' in request.data:
        request.data._mutable = True if hasattr(request.data, '_mutable') else None
        request.data['username'] = request.data['email']
    
    view = TokenObtainPairView.as_view()
    response = view(request._request)
    
    # Rename tokens to match OpenAPI spec
    if response.status_code == 200:
        data = response.data
        return Response({
            'access': data.get('access'),
            'refresh': data.get('refresh')
        })
    return response

@api_view(['GET'])
@permission_classes([AllowAny])
def openapi_schema(request):
    """
    Simple OpenAPI schema endpoint.
    Returns a link to the openapi.yaml file.
    """
    return Response({
        'openapi': '3.0.3',
        'info': {
            'title': 'Lung Cancer EHR Platform API',
            'version': '1.0.0',
            'description': 'Clinical data intelligence platform for lung cancer research'
        },
        'servers': [
            {'url': 'http://localhost:8000', 'description': 'Development server'}
        ],
        'paths': {
            '/api/token/': {
                'post': {
                    'summary': 'Obtain JWT token',
                    'description': 'Authenticate and receive access and refresh tokens'
                }
            },
            '/api/v1/search/patients-simple/': {
                'post': {
                    'summary': 'Search patients',
                    'description': 'Search for patients with filtering options'
                }
            },
            '/api/v1/search/chat/': {
                'post': {
                    'summary': 'AI chat interface',
                    'description': 'Natural language query for patient data'
                }
            }
        }
    })

urlpatterns = [
    # Admin interface
    path('admin/', admin.site.urls),
    
    # JWT Authentication (matching OpenAPI spec)
    path('api/token/', custom_token_obtain, name='token_obtain'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # OpenAPI schema endpoint
    path('api/openapi/', openapi_schema, name='openapi-schema'),
    
    # API v1 endpoints
    path('api/v1/patients/', include('apps.patients.urls')),
    path('api/v1/conditions/', include('apps.conditions.urls')),
    path('api/v1/observations/', include('apps.observations.urls')),
    path('api/v1/procedures/', include('apps.procedures.urls')),
    path('api/v1/medications/', include('apps.medications.urls')),
    path('api/v1/users/', include('apps.users.urls')),
    path('api/v1/search/', include('apps.search.urls')),
]

# Try to add drf-yasg if available
try:
    from drf_yasg.views import get_schema_view
    from drf_yasg import openapi
    from rest_framework import permissions
    
    schema_view = get_schema_view(
        openapi.Info(
            title="Lung Cancer EHR Platform API",
            default_version='v1.0.0',
            description="Clinical data intelligence platform for lung cancer research",
        ),
        public=True,
        permission_classes=[permissions.AllowAny],
    )
    
    urlpatterns += [
        path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
        path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    ]
except ImportError:
    # drf-yasg not available, that's okay
    pass

# Serve media and static files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
