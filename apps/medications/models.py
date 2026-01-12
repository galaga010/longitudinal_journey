"""
Medication models for lung cancer EHR platform.

FHIR-compliant Medication and MedicationStatement resources.
"""

import uuid
from django.db import models
from django.utils import timezone


class Medication(models.Model):
    """Medication resource model."""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    fhir_id = models.CharField(max_length=64, unique=True, db_index=True)
    
    patient = models.ForeignKey(
        'patients.Patient',
        on_delete=models.CASCADE,
        related_name='medications'
    )
    
    code_system = models.CharField(max_length=255)
    code_value = models.CharField(max_length=50)
    code_display = models.CharField(max_length=500)
    
    status = models.CharField(max_length=50, default='active')
    
    dosage_text = models.TextField(blank=True)
    dosage_quantity = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    dosage_unit = models.CharField(max_length=50, blank=True)
    
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    
    is_chemotherapy = models.BooleanField(default=False, db_index=True)
    is_immunotherapy = models.BooleanField(default=False, db_index=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'medications'
        ordering = ['-start_date']
