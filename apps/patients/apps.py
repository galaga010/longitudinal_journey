"""
Patient application configuration.
"""

from django.apps import AppConfig


class PatientsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.patients'
    verbose_name = 'Patients'
    
    def ready(self):
        """
        Import signals when app is ready.
        """
        # Import signals here when needed
        pass
