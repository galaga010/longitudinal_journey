"""
Procedure models - Clinical procedures.

Aligned with HL7 FHIR R4 Procedure Resource.
"""

import uuid
from django.db import models
from apps.patients.models import Patient


class Procedure(models.Model):
    """
    Clinical procedures performed on patients.
    """
    
    class Status(models.TextChoices):
        PREPARATION = 'preparation', 'Preparation'
        IN_PROGRESS = 'in-progress', 'In Progress'
        NOT_DONE = 'not-done', 'Not Done'
        ON_HOLD = 'on-hold', 'On Hold'
        STOPPED = 'stopped', 'Stopped'
        COMPLETED = 'completed', 'Completed'
        ENTERED_IN_ERROR = 'entered-in-error', 'Entered in Error'
        UNKNOWN = 'unknown', 'Unknown'
    
    # Primary identifiers
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    fhir_id = models.CharField(max_length=64, unique=True, db_index=True)
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='procedures'
    )
    
    # Coding
    code_system = models.CharField(max_length=255)
    code_value = models.CharField(max_length=50, db_index=True)
    code_display = models.CharField(max_length=500)
    
    # Status
    status = models.CharField(
        max_length=50,
        choices=Status.choices,
        default=Status.COMPLETED
    )
    
    # Temporal
    performed_datetime = models.DateTimeField(
        blank=True,
        null=True,
        db_index=True
    )
    
    # Lung-specific
    is_lung_procedure = models.BooleanField(
        default=False,
        db_index=True
    )
    procedure_type = models.CharField(
        max_length=100,
        blank=True,
        default='',
        help_text="biopsy, resection, LDCT, etc."
    )
    
    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'procedures'
        ordering = ['-performed_datetime']
        verbose_name = 'Procedure'
        verbose_name_plural = 'Procedures'
        indexes = [
            models.Index(fields=['patient', 'performed_datetime']),
            models.Index(fields=['code_value']),
            models.Index(fields=['is_lung_procedure']),
        ]
    
    def __str__(self):
        return f"{self.patient.full_name}: {self.code_display}"
