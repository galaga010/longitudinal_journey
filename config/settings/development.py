"""
Development settings for lung cancer EHR platform.
"""

from .base import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1', '0.0.0.0']

# Development database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': env('DB_NAME', default='lung_cancer_ehr'),
        'USER': env('DB_USER', default='postgres'),
        'PASSWORD': env('DB_PASSWORD', default=''),
        'HOST': env('DB_HOST', default='localhost'),
        'PORT': env('DB_PORT', default='5432'),
        'CONN_MAX_AGE': 0,  # Close connections after each request in dev
    }
}

# Disable pgvector if not installed (temporary)
USE_PGVECTOR = env.bool('USE_PGVECTOR', default=False)

# Development CORS settings
CORS_ALLOW_ALL_ORIGINS = True

# Email backend for development
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Development static files
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

# Disable secure cookies in development
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False

# Development logging
LOGGING['handlers']['console']['level'] = 'DEBUG'
LOGGING['loggers']['django']['level'] = 'INFO'
LOGGING['loggers']['apps']['level'] = 'DEBUG'

# Celery configuration for development
CELERY_TASK_ALWAYS_EAGER = True  # Execute tasks synchronously in dev
CELERY_TASK_EAGER_PROPAGATES = True

# Allow password validators to be less strict in development
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 8,  # Less strict than production
        }
    },
]

print("🚀 Running in DEVELOPMENT mode")
print(f"📊 Database: {DATABASES['default']['NAME']}@{DATABASES['default']['HOST']}")
print(f"🔧 Debug: {DEBUG}")
print(f"🔌 pgvector: {'Enabled' if USE_PGVECTOR else 'Disabled (install pgvector to enable)'}")
