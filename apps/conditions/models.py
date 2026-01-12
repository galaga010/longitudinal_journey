"""
Condition models for lung cancer EHR platform.

FHIR-compliant Condition resource for diagnoses and health conditions.
IEC 62304 & 21 CFR 820 compliant.
"""

import uuid
from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.utils import timezone


class ClinicalStatus(models.TextChoices):
    """Clinical status of the condition."""
    ACTIVE = 'active', 'Active'
    RECURRENCE = 'recurrence', 'Recurrence'
    RELAPSE = 'relapse', 'Relapse'
    INACTIVE = 'inactive', 'Inactive'
    REMISSION = 'remission', 'Remission'
    RESOLVED = 'resolved', 'Resolved'


class VerificationStatus(models.TextChoices):
    """Verification status of the condition."""
    UNCONFIRMED = 'unconfirmed', 'Unconfirmed'
    PROVISIONAL = 'provisional', 'Provisional'
    DIFFERENTIAL = 'differential', 'Differential'
    CONFIRMED = 'confirmed', 'Confirmed'
    REFUTED = 'refuted', 'Refuted'
    ENTERED_IN_ERROR = 'entered-in-error', 'Entered in Error'


class Severity(models.TextChoices):
    """Severity of the condition."""
    MILD = 'mild', 'Mild'
    MODERATE = 'moderate', 'Moderate'
    SEVERE = 'severe', 'Severe'


class CancerStage(models.TextChoices):
    """TNM staging for lung cancer."""
    STAGE_0 = '0', 'Stage 0'
    STAGE_IA1 = 'IA1', 'Stage IA1'
    STAGE_IA2 = 'IA2', 'Stage IA2'
    STAGE_IA3 = 'IA3', 'Stage IA3'
    STAGE_IB = 'IB', 'Stage IB'
    STAGE_IIA = 'IIA', 'Stage IIA'
    STAGE_IIB = 'IIB', 'Stage IIB'
    STAGE_IIIA = 'IIIA', 'Stage IIIA'
    STAGE_IIIB = 'IIIB', 'Stage IIIB'
    STAGE_IIIC = 'IIIC', 'Stage IIIC'
    STAGE_IVA = 'IVA', 'Stage IVA'
    STAGE_IVB = 'IVB', 'Stage IVB'


class Condition(models.Model):
    """
    FHIR-compliant Condition resource model.
    
    Stores diagnoses and health conditions, with special emphasis
    on lung cancer and related conditions.
    """
    
    # Primary identification
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Internal UUID for condition"
    )
    
    fhir_id = models.CharField(
        max_length=64,
        unique=True,
        db_index=True,
        help_text="FHIR resource ID from source system"
    )
    
    # Patient association
    patient = models.ForeignKey(
        'patients.Patient',
        on_delete=models.CASCADE,
        related_name='conditions',
        db_index=True,
        help_text="Associated patient"
    )
    
    # Clinical coding (supports multiple coding systems)
    code_system = models.CharField(
        max_length=255,
        db_index=True,
        help_text="Coding system (SNOMED-CT, ICD-10, ICD-9)"
    )
    
    code_value = models.CharField(
        max_length=50,
        db_index=True,
        help_text="Diagnosis code"
    )
    
    code_display = models.CharField(
        max_length=500,
        help_text="Human-readable diagnosis description"
    )
    
    # Additional codes (for mapping between systems)
    icd10_codes = ArrayField(
        models.CharField(max_length=10),
        blank=True,
        default=list,
        help_text="ICD-10 codes"
    )
    
    snomed_codes = ArrayField(
        models.CharField(max_length=20),
        blank=True,
        default=list,
        help_text="SNOMED-CT codes"
    )
    
    # Clinical status
    clinical_status = models.CharField(
        max_length=50,
        choices=ClinicalStatus.choices,
        default=ClinicalStatus.ACTIVE,
        db_index=True,
        help_text="Clinical status of condition"
    )
    
    verification_status = models.CharField(
        max_length=50,
        choices=VerificationStatus.choices,
        default=VerificationStatus.CONFIRMED,
        db_index=True,
        help_text="Verification status"
    )
    
    # Categories
    category = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Category (problem-list-item, encounter-diagnosis)"
    )
    
    severity = models.CharField(
        max_length=50,
        choices=Severity.choices,
        blank=True,
        help_text="Severity of condition"
    )
    
    # Body site
    body_site_code = models.CharField(
        max_length=50,
        blank=True,
        help_text="SNOMED body site code"
    )
    
    body_site_display = models.CharField(
        max_length=200,
        blank=True,
        help_text="Body site description"
    )
    
    # Temporal information
    onset_datetime = models.DateTimeField(
        null=True,
        blank=True,
        db_index=True,
        help_text="When condition started"
    )
    
    onset_age = models.IntegerField(
        null=True,
        blank=True,
        help_text="Age at onset (years)"
    )
    
    abatement_datetime = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When condition resolved"
    )
    
    abatement_age = models.IntegerField(
        null=True,
        blank=True,
        help_text="Age at resolution (years)"
    )
    
    recorded_date = models.DateField(
        db_index=True,
        help_text="When condition was recorded"
    )
    
    # Encounter association
    encounter_id = models.CharField(
        max_length=64,
        blank=True,
        db_index=True,
        help_text="Associated encounter ID"
    )
    
    # Recorder information
    recorder_name = models.CharField(
        max_length=200,
        blank=True,
        help_text="Who recorded the condition"
    )
    
    recorder_role = models.CharField(
        max_length=100,
        blank=True,
        help_text="Role of recorder"
    )
    
    # === LUNG CANCER SPECIFIC FIELDS ===
    is_lung_cancer = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Is this a lung cancer diagnosis"
    )
    
    is_primary_cancer = models.BooleanField(
        default=False,
        help_text="Is this the primary cancer"
    )
    
    is_metastasis = models.BooleanField(
        default=False,
        help_text="Is this a metastasis"
    )
    
    cancer_stage = models.CharField(
        max_length=20,
        choices=CancerStage.choices,
        blank=True,
        db_index=True,
        help_text="TNM cancer stage"
    )
    
    tnm_t = models.CharField(
        max_length=10,
        blank=True,
        help_text="T classification (tumor size)"
    )
    
    tnm_n = models.CharField(
        max_length=10,
        blank=True,
        help_text="N classification (lymph nodes)"
    )
    
    tnm_m = models.CharField(
        max_length=10,
        blank=True,
        help_text="M classification (metastasis)"
    )
    
    histology_type = models.CharField(
        max_length=100,
        blank=True,
        db_index=True,
        help_text="Histology type (adenocarcinoma, squamous, small cell, etc.)"
    )
    
    grade = models.CharField(
        max_length=50,
        blank=True,
        help_text="Tumor grade (well/moderately/poorly differentiated)"
    )
    
    # Genetic markers
    egfr_mutation = models.CharField(
        max_length=100,
        blank=True,
        help_text="EGFR mutation status"
    )
    
    alk_rearrangement = models.CharField(
        max_length=100,
        blank=True,
        help_text="ALK rearrangement status"
    )
    
    ros1_rearrangement = models.CharField(
        max_length=100,
        blank=True,
        help_text="ROS1 rearrangement status"
    )
    
    pdl1_expression = models.CharField(
        max_length=100,
        blank=True,
        help_text="PD-L1 expression level"
    )
    
    kras_mutation = models.CharField(
        max_length=100,
        blank=True,
        help_text="KRAS mutation status"
    )
    
    # === RELATED CONDITIONS (Important for lung cancer) ===
    is_copd = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Is this a COPD diagnosis"
    )
    
    is_emphysema = models.BooleanField(
        default=False,
        help_text="Is this an emphysema diagnosis"
    )
    
    is_pneumonia = models.BooleanField(
        default=False,
        help_text="Is this a pneumonia diagnosis"
    )
    
    is_pulmonary_nodule = models.BooleanField(
        default=False,
        help_text="Is this a pulmonary nodule"
    )
    
    # === EVIDENCE & SUPPORTING INFORMATION ===
    evidence_codes = ArrayField(
        models.CharField(max_length=50),
        blank=True,
        default=list,
        help_text="Supporting evidence codes"
    )
    
    evidence_detail = models.TextField(
        blank=True,
        help_text="Detailed evidence description"
    )
    
    # Clinical notes
    notes = models.TextField(
        blank=True,
        help_text="Additional clinical notes"
    )
    
    # === DATA QUALITY ===
    confidence_score = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Diagnostic confidence (0-1)"
    )
    
    # === DATA SOURCE ===
    source_dataset = models.CharField(
        max_length=100,
        blank=True,
        db_index=True,
        default='synthea',
        help_text="Source dataset (synthea, mimic, nlst, etc.)"
    )
    
    # === METADATA ===
    created_at = models.DateTimeField(
        default=timezone.now,
        db_index=True,
        help_text="Record creation timestamp"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Last update timestamp"
    )
    
    # JSON field for additional FHIR extensions
    fhir_extensions = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional FHIR extensions"
    )
    
    class Meta:
        """Model metadata."""
        db_table = 'conditions'
        ordering = ['-onset_datetime', '-recorded_date']
        indexes = [
            models.Index(fields=['patient', 'is_lung_cancer']),
            models.Index(fields=['clinical_status', 'verification_status']),
            models.Index(fields=['code_system', 'code_value']),
            models.Index(fields=['is_lung_cancer', 'cancer_stage']),
            models.Index(fields=['is_copd', 'is_emphysema']),
            models.Index(fields=['histology_type']),
        ]
        verbose_name = 'Condition'
        verbose_name_plural = 'Conditions'
    
    def __str__(self):
        """String representation."""
        return f"{self.code_display} - {self.patient}"
    
    def save(self, *args, **kwargs):
        """Override save to set flags based on codes."""
        # Auto-detect lung cancer based on ICD-10 codes
        lung_cancer_icd10_prefixes = ['C34', 'C78.0']  # Primary and secondary lung cancer
        if self.code_system == 'ICD-10' and any(
            self.code_value.startswith(prefix) for prefix in lung_cancer_icd10_prefixes
        ):
            self.is_lung_cancer = True
        
        # Auto-detect COPD
        copd_icd10_codes = ['J44', 'J44.0', 'J44.1', 'J44.9']
        if self.code_system == 'ICD-10' and any(
            self.code_value.startswith(code) for code in copd_icd10_codes
        ):
            self.is_copd = True
        
        # Auto-detect emphysema
        emphysema_icd10_codes = ['J43', 'J43.0', 'J43.1', 'J43.2', 'J43.8', 'J43.9']
        if self.code_system == 'ICD-10' and any(
            self.code_value.startswith(code) for code in emphysema_icd10_codes
        ):
            self.is_emphysema = True
        
        super().save(*args, **kwargs)
        
        # Update patient flags
        if self.is_lung_cancer:
            self.patient.has_lung_cancer = True
            if self.cancer_stage:
                self.patient.cancer_stage = self.cancer_stage
            if self.histology_type:
                self.patient.cancer_histology = self.histology_type
            if self.onset_datetime:
                self.patient.cancer_diagnosis_date = self.onset_datetime.date()
            self.patient.save(update_fields=[
                'has_lung_cancer', 'cancer_stage', 
                'cancer_histology', 'cancer_diagnosis_date'
            ])
        
        if self.is_copd:
            self.patient.copd_diagnosis = True
            self.patient.save(update_fields=['copd_diagnosis'])


class ConditionStage(models.Model):
    """
    Staging information for conditions (primarily cancer).
    
    Allows tracking of stage progression over time.
    """
    
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    
    condition = models.ForeignKey(
        Condition,
        on_delete=models.CASCADE,
        related_name='stages'
    )
    
    stage = models.CharField(
        max_length=20,
        choices=CancerStage.choices,
        help_text="Cancer stage"
    )
    
    assessment_date = models.DateField(
        help_text="Date of staging assessment"
    )
    
    summary = models.TextField(
        blank=True,
        help_text="Staging summary"
    )
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        """Model metadata."""
        db_table = 'condition_stages'
        ordering = ['-assessment_date']
        unique_together = [['condition', 'assessment_date']]
