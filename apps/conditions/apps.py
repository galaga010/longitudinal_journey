"""
Conditions application configuration.
"""

from django.apps import AppConfig


class ConditionsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.conditions'
    verbose_name = 'Conditions'
