"""
Observation models for lung cancer EHR platform.

FHIR-compliant Observation resource for lab results, vital signs, and imaging findings.
IEC 62304 & 21 CFR 820 compliant.
"""

import uuid
from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class ObservationStatus(models.TextChoices):
    """Status of the observation."""
    REGISTERED = 'registered', 'Registered'
    PRELIMINARY = 'preliminary', 'Preliminary'
    FINAL = 'final', 'Final'
    AMENDED = 'amended', 'Amended'
    CORRECTED = 'corrected', 'Corrected'
    CANCELLED = 'cancelled', 'Cancelled'
    ENTERED_IN_ERROR = 'entered-in-error', 'Entered in Error'
    UNKNOWN = 'unknown', 'Unknown'


class ObservationCategory(models.TextChoices):
    """Category of observation."""
    VITAL_SIGNS = 'vital-signs', 'Vital Signs'
    LABORATORY = 'laboratory', 'Laboratory'
    IMAGING = 'imaging', 'Imaging'
    SURVEY = 'survey', 'Survey'
    EXAM = 'exam', 'Exam'
    SOCIAL_HISTORY = 'social-history', 'Social History'


class LungRADSCategory(models.TextChoices):
    """Lung-RADS categories for LDCT screening."""
    CATEGORY_0 = '0', 'Incomplete'
    CATEGORY_1 = '1', 'Negative'
    CATEGORY_2 = '2', 'Benign'
    CATEGORY_3 = '3', 'Probably Benign'
    CATEGORY_4A = '4A', 'Suspicious'
    CATEGORY_4B = '4B', 'Very Suspicious'
    CATEGORY_4X = '4X', 'Very Suspicious with Features'
    CATEGORY_S = 'S', 'Significant Other'


class Observation(models.Model):
    """
    FHIR-compliant Observation resource model.
    
    Stores lab results, vital signs, imaging findings, and other clinical observations
    with special emphasis on lung cancer screening and biomarkers.
    """
    
    # Primary identification
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Internal UUID for observation"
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
        related_name='observations',
        db_index=True,
        help_text="Associated patient"
    )
    
    # Encounter association
    encounter_id = models.CharField(
        max_length=64,
        blank=True,
        db_index=True,
        help_text="Associated encounter ID"
    )
    
    # Status
    status = models.CharField(
        max_length=50,
        choices=ObservationStatus.choices,
        default=ObservationStatus.FINAL,
        db_index=True,
        help_text="Observation status"
    )
    
    # Category
    category = models.CharField(
        max_length=50,
        choices=ObservationCategory.choices,
        db_index=True,
        help_text="Observation category"
    )
    
    # Coding (supports multiple coding systems)
    code_system = models.CharField(
        max_length=255,
        db_index=True,
        help_text="Coding system (LOINC, SNOMED-CT)"
    )
    
    code_value = models.CharField(
        max_length=50,
        db_index=True,
        help_text="Observation code"
    )
    
    code_display = models.CharField(
        max_length=500,
        help_text="Human-readable observation description"
    )
    
    # Additional codes
    loinc_codes = ArrayField(
        models.CharField(max_length=20),
        blank=True,
        default=list,
        help_text="LOINC codes"
    )
    
    snomed_codes = ArrayField(
        models.CharField(max_length=20),
        blank=True,
        default=list,
        help_text="SNOMED-CT codes"
    )
    
    # === VALUES (Multiple types supported) ===
    # Quantity value
    value_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        null=True,
        blank=True,
        help_text="Numeric value"
    )
    
    value_unit = models.CharField(
        max_length=50,
        blank=True,
        help_text="Unit of measure"
    )
    
    value_comparator = models.CharField(
        max_length=2,
        blank=True,
        help_text="< | <= | >= | >"
    )
    
    # String value
    value_string = models.TextField(
        blank=True,
        help_text="String value"
    )
    
    # Codeable concept value
    value_codeable_concept = models.CharField(
        max_length=255,
        blank=True,
        help_text="Coded value"
    )
    
    # Boolean value
    value_boolean = models.BooleanField(
        null=True,
        blank=True,
        help_text="Boolean value"
    )
    
    # Range values
    value_low = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        null=True,
        blank=True,
        help_text="Low range value"
    )
    
    value_high = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        null=True,
        blank=True,
        help_text="High range value"
    )
    
    # Reference ranges
    reference_range_low = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        null=True,
        blank=True,
        help_text="Reference range low"
    )
    
    reference_range_high = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        null=True,
        blank=True,
        help_text="Reference range high"
    )
    
    reference_range_text = models.CharField(
        max_length=200,
        blank=True,
        help_text="Reference range description"
    )
    
    # Interpretation
    interpretation_code = models.CharField(
        max_length=50,
        blank=True,
        help_text="Interpretation code (H, L, N, etc.)"
    )
    
    interpretation_text = models.CharField(
        max_length=200,
        blank=True,
        help_text="Interpretation description"
    )
    
    # Temporal information
    effective_datetime = models.DateTimeField(
        db_index=True,
        help_text="When observation was made"
    )
    
    issued = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When observation was issued"
    )
    
    # Performer
    performer_name = models.CharField(
        max_length=200,
        blank=True,
        help_text="Who performed the observation"
    )
    
    performer_role = models.CharField(
        max_length=100,
        blank=True,
        help_text="Role of performer"
    )
    
    # === LDCT SCREENING SPECIFIC FIELDS ===
    is_ldct_result = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Is this an LDCT screening result"
    )
    
    lung_rads_category = models.CharField(
        max_length=10,
        choices=LungRADSCategory.choices,
        blank=True,
        db_index=True,
        help_text="Lung-RADS category"
    )
    
    nodule_count = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text="Number of nodules detected"
    )
    
    largest_nodule_size_mm = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text="Size of largest nodule in mm"
    )
    
    nodule_location = models.CharField(
        max_length=200,
        blank=True,
        help_text="Location of nodule(s)"
    )
    
    nodule_characteristics = models.TextField(
        blank=True,
        help_text="Nodule characteristics (solid, ground-glass, etc.)"
    )
    
    # === VITAL SIGNS SPECIFIC ===
    is_vital_sign = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Is this a vital sign"
    )
    
    # === LAB RESULT SPECIFIC ===
    is_lab_result = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Is this a lab result"
    )
    
    specimen_type = models.CharField(
        max_length=100,
        blank=True,
        help_text="Type of specimen (blood, urine, tissue, etc.)"
    )
    
    # === BIOMARKER SPECIFIC (for lung cancer) ===
    is_biomarker = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Is this a biomarker result"
    )
    
    biomarker_name = models.CharField(
        max_length=100,
        blank=True,
        db_index=True,
        help_text="Name of biomarker (CEA, CYFRA 21-1, NSE, etc.)"
    )
    
    # === SMOKING HISTORY OBSERVATION ===
    is_smoking_observation = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Is this a smoking history observation"
    )
    
    pack_years_observed = models.DecimalField(
        max_digits=5,
        decimal_places=1,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text="Pack-years observed"
    )
    
    # === PULMONARY FUNCTION TEST ===
    is_pft = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Is this a pulmonary function test"
    )
    
    fev1_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(150)],
        help_text="FEV1 percent predicted"
    )
    
    fvc_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(150)],
        help_text="FVC percent predicted"
    )
    
    fev1_fvc_ratio = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        help_text="FEV1/FVC ratio"
    )
    
    # === GENETIC/MOLECULAR TESTING ===
    is_genetic_test = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Is this a genetic/molecular test"
    )
    
    gene_name = models.CharField(
        max_length=100,
        blank=True,
        help_text="Gene tested (EGFR, ALK, ROS1, etc.)"
    )
    
    mutation_type = models.CharField(
        max_length=200,
        blank=True,
        help_text="Type of mutation detected"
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
    
    # Method
    method_code = models.CharField(
        max_length=50,
        blank=True,
        help_text="Method code"
    )
    
    method_display = models.CharField(
        max_length=200,
        blank=True,
        help_text="Method description"
    )
    
    # Device
    device_name = models.CharField(
        max_length=200,
        blank=True,
        help_text="Device used"
    )
    
    # Notes
    notes = models.TextField(
        blank=True,
        help_text="Additional notes"
    )
    
    # === DATA QUALITY ===
    confidence_score = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        help_text="Result confidence (0-1)"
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
    
    # Related observations
    related_observations = models.ManyToManyField(
        'self',
        blank=True,
        symmetrical=False,
        related_name='derived_from'
    )
    
    class Meta:
        """Model metadata."""
        db_table = 'observations'
        ordering = ['-effective_datetime', '-created_at']
        indexes = [
            models.Index(fields=['patient', 'category', '-effective_datetime']),
            models.Index(fields=['code_system', 'code_value']),
            models.Index(fields=['is_ldct_result', 'lung_rads_category']),
            models.Index(fields=['is_lab_result', 'biomarker_name']),
            models.Index(fields=['is_vital_sign', '-effective_datetime']),
            models.Index(fields=['is_genetic_test', 'gene_name']),
        ]
        verbose_name = 'Observation'
        verbose_name_plural = 'Observations'
    
    def __str__(self):
        """String representation."""
        value = self.get_display_value()
        return f"{self.code_display}: {value} ({self.patient})"
    
    def get_display_value(self):
        """Get a human-readable value."""
        if self.value_quantity is not None:
            value = f"{self.value_quantity}"
            if self.value_comparator:
                value = f"{self.value_comparator}{value}"
            if self.value_unit:
                value = f"{value} {self.value_unit}"
            return value
        elif self.value_string:
            return self.value_string
        elif self.value_codeable_concept:
            return self.value_codeable_concept
        elif self.value_boolean is not None:
            return "Yes" if self.value_boolean else "No"
        elif self.value_low is not None and self.value_high is not None:
            return f"{self.value_low}-{self.value_high}"
        return "No value"
    
    def is_abnormal(self):
        """Check if observation is abnormal based on reference ranges."""
        if self.interpretation_code in ['H', 'HH', 'L', 'LL', 'A', 'AA']:
            return True
        
        if (self.value_quantity is not None and 
            self.reference_range_low is not None and 
            self.reference_range_high is not None):
            return (self.value_quantity < self.reference_range_low or 
                   self.value_quantity > self.reference_range_high)
        
        return False
    
    def save(self, *args, **kwargs):
        """Override save to set flags based on codes."""
        # Auto-detect LDCT results
        ldct_loinc_codes = ['87278-0', '24627-2']  # CT Chest codes
        if self.code_system == 'LOINC' and self.code_value in ldct_loinc_codes:
            self.is_ldct_result = True
            self.category = ObservationCategory.IMAGING
        
        # Auto-detect vital signs
        vital_sign_codes = [
            '8310-5',   # Body temperature
            '8867-4',   # Heart rate
            '9279-1',   # Respiratory rate
            '8480-6',   # Systolic blood pressure
            '8462-4',   # Diastolic blood pressure
            '2708-6',   # Oxygen saturation
        ]
        if self.code_system == 'LOINC' and self.code_value in vital_sign_codes:
            self.is_vital_sign = True
            self.category = ObservationCategory.VITAL_SIGNS
        
        # Auto-detect smoking observations
        smoking_loinc_codes = ['72166-2', '87739-1', '11366-2']
        if self.code_system == 'LOINC' and self.code_value in smoking_loinc_codes:
            self.is_smoking_observation = True
            self.category = ObservationCategory.SOCIAL_HISTORY
        
        super().save(*args, **kwargs)
        
        # Update patient LDCT information if this is an LDCT result
        if self.is_ldct_result and self.effective_datetime:
            self.patient.ldct_last_date = self.effective_datetime.date()
            if self.lung_rads_category:
                self.patient.lung_rads_category = self.lung_rads_category
            self.patient.save(update_fields=['ldct_last_date', 'lung_rads_category'])
