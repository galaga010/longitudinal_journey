"""
Test settings for the lung cancer EHR platform.
"""

from .base import *

# Use in-memory SQLite for tests
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}

# Disable migrations for speed
class DisableMigrations:
    def __contains__(self, item):
        return True

MIGRATION_MODULES = DisableMigrations()

# Override for tests
SECRET_KEY = 'test-secret-key-not-for-production'
LLM_ENABLED = False
OPENAI_API_KEY = ''

# Speed up password hashing
PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']

# Disable debug toolbar in tests
DEBUG = False
