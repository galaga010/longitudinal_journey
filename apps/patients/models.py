"""
Patient models for lung cancer EHR platform.

FHIR-compliant patient resource with extensions for lung cancer research.
IEC 62304 & 21 CFR 820 compliant.
"""

import uuid
from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class SmokingStatus(models.TextChoices):
    """Smoking status choices aligned with FHIR."""
    NEVER = 'never', 'Never Smoker'
    FORMER = 'former', 'Former Smoker'
    CURRENT = 'current', 'Current Smoker'
    UNKNOWN = 'unknown', 'Unknown'


class Gender(models.TextChoices):
    """Gender choices aligned with FHIR."""
    MALE = 'male', 'Male'
    FEMALE = 'female', 'Female'
    OTHER = 'other', 'Other'
    UNKNOWN = 'unknown', 'Unknown'


class MaritalStatus(models.TextChoices):
    """Marital status choices aligned with FHIR."""
    SINGLE = 'single', 'Single'
    MARRIED = 'married', 'Married'
    DIVORCED = 'divorced', 'Divorced'
    WIDOWED = 'widowed', 'Widowed'
    SEPARATED = 'separated', 'Separated'
    REGISTERED_PARTNERSHIP = 'registered', 'Registered Partnership'
    UNKNOWN = 'unknown', 'Unknown'


class Patient(models.Model):
    """
    FHIR-compliant Patient resource model.
    
    Stores demographic and clinical metadata for patients,
    with special emphasis on lung cancer risk factors.
    """
    
    # Primary identification
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Internal UUID for patient"
    )
    
    fhir_id = models.CharField(
        max_length=64,
        unique=True,
        db_index=True,
        help_text="FHIR resource ID from source system"
    )
    
    # Identifiers
    identifier_mrn = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        db_index=True,
        help_text="Medical Record Number"
    )
    
    identifier_ssn_last4 = models.CharField(
        max_length=4,
        blank=True,
        null=True,
        help_text="Last 4 digits of SSN (for matching only)"
    )
    
    # Name information
    name_given = models.CharField(
        max_length=100,
        blank=True,
        help_text="Given/first name"
    )
    
    name_family = models.CharField(
        max_length=100,
        blank=True,
        help_text="Family/last name"
    )
    
    name_middle = models.CharField(
        max_length=100,
        blank=True,
        help_text="Middle name"
    )
    
    name_prefix = models.CharField(
        max_length=20,
        blank=True,
        help_text="Name prefix (Mr., Ms., Dr., etc.)"
    )
    
    name_suffix = models.CharField(
        max_length=20,
        blank=True,
        help_text="Name suffix (Jr., III, etc.)"
    )
    
    # Demographics
    birth_date = models.DateField(
        null=True,
        blank=True,
        db_index=True,
        help_text="Date of birth"
    )
    
    gender = models.CharField(
        max_length=20,
        choices=Gender.choices,
        default=Gender.UNKNOWN,
        db_index=True,
        help_text="Administrative gender"
    )
    
    race = models.CharField(
        max_length=100,
        blank=True,
        help_text="Race category"
    )
    
    ethnicity = models.CharField(
        max_length=100,
        blank=True,
        help_text="Ethnicity category"
    )
    
    # Deceased status
    deceased_boolean = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Whether patient is deceased"
    )
    
    deceased_datetime = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Date/time of death if known"
    )
    
    # Address information
    address_line1 = models.CharField(
        max_length=255,
        blank=True,
        help_text="Street address line 1"
    )
    
    address_line2 = models.CharField(
        max_length=255,
        blank=True,
        help_text="Street address line 2"
    )
    
    address_city = models.CharField(
        max_length=100,
        blank=True,
        db_index=True,
        help_text="City"
    )
    
    address_state = models.CharField(
        max_length=50,
        blank=True,
        db_index=True,
        help_text="State/Province"
    )
    
    address_postal_code = models.CharField(
        max_length=20,
        blank=True,
        help_text="ZIP/Postal code"
    )
    
    address_country = models.CharField(
        max_length=100,
        blank=True,
        default='USA',
        help_text="Country"
    )
    
    # Contact information
    phone_home = models.CharField(
        max_length=20,
        blank=True,
        help_text="Home phone number"
    )
    
    phone_mobile = models.CharField(
        max_length=20,
        blank=True,
        help_text="Mobile phone number"
    )
    
    email = models.EmailField(
        blank=True,
        help_text="Email address"
    )
    
    # Social information
    marital_status = models.CharField(
        max_length=50,
        choices=MaritalStatus.choices,
        default=MaritalStatus.UNKNOWN,
        help_text="Marital status"
    )
    
    language_preferred = models.CharField(
        max_length=10,
        blank=True,
        default='en',
        help_text="Preferred language (ISO 639-1)"
    )
    
    # Insurance information
    insurance_provider = models.CharField(
        max_length=255,
        blank=True,
        help_text="Primary insurance provider"
    )
    
    insurance_plan = models.CharField(
        max_length=255,
        blank=True,
        help_text="Insurance plan name"
    )
    
    insurance_member_id = models.CharField(
        max_length=100,
        blank=True,
        help_text="Insurance member ID"
    )
    
    # === SMOKING HISTORY FIELDS (Critical for lung cancer research) ===
    smoking_status = models.CharField(
        max_length=50,
        choices=SmokingStatus.choices,
        default=SmokingStatus.UNKNOWN,
        db_index=True,
        help_text="Current smoking status"
    )
    
    pack_years = models.DecimalField(
        max_digits=5,
        decimal_places=1,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(999.9)],
        db_index=True,
        help_text="Pack-years of smoking (packs/day × years)"
    )
    
    smoking_start_date = models.DateField(
        null=True,
        blank=True,
        help_text="Date started smoking"
    )
    
    smoking_quit_date = models.DateField(
        null=True,
        blank=True,
        help_text="Date quit smoking (if former smoker)"
    )
    
    cigarettes_per_day = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(200)],
        help_text="Average cigarettes per day"
    )
    
    # === LUNG CANCER RISK FACTORS ===
    family_history_lung_cancer = models.BooleanField(
        default=False,
        help_text="Family history of lung cancer"
    )
    
    occupational_exposure = models.BooleanField(
        default=False,
        help_text="Occupational exposure to carcinogens"
    )
    
    radon_exposure = models.BooleanField(
        default=False,
        help_text="Known radon exposure"
    )
    
    asbestos_exposure = models.BooleanField(
        default=False,
        help_text="Known asbestos exposure"
    )
    
    copd_diagnosis = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Has COPD diagnosis"
    )
    
    # === SCREENING ELIGIBILITY ===
    ldct_eligible = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Eligible for LDCT screening per USPSTF guidelines"
    )
    
    ldct_last_date = models.DateField(
        null=True,
        blank=True,
        help_text="Date of last LDCT scan"
    )
    
    lung_rads_category = models.CharField(
        max_length=10,
        blank=True,
        help_text="Latest Lung-RADS category (1-4X)"
    )
    
    # === CANCER STATUS (denormalized for performance) ===
    has_lung_cancer = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Has lung cancer diagnosis"
    )
    
    cancer_stage = models.CharField(
        max_length=20,
        blank=True,
        db_index=True,
        help_text="Cancer stage (IA, IB, IIA, IIB, IIIA, IIIB, IV)"
    )
    
    cancer_histology = models.CharField(
        max_length=100,
        blank=True,
        help_text="Cancer histology type (NSCLC, SCLC, etc.)"
    )
    
    cancer_diagnosis_date = models.DateField(
        null=True,
        blank=True,
        help_text="Date of cancer diagnosis"
    )
    
    # === CLINICAL TRIAL ENROLLMENT ===
    in_clinical_trial = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Currently enrolled in clinical trial"
    )
    
    clinical_trial_ids = ArrayField(
        models.CharField(max_length=50),
        blank=True,
        default=list,
        help_text="List of clinical trial identifiers"
    )
    
    # === DATA SOURCE & QUALITY ===
    source_dataset = models.CharField(
        max_length=100,
        blank=True,
        db_index=True,
        help_text="Source dataset (synthea, mimic, nlst, etc.)"
    )
    
    data_quality_score = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        help_text="Data quality score (0-1)"
    )
    
    data_completeness = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        help_text="Data completeness score (0-1)"
    )
    
    # === METADATA ===
    created_at = models.DateTimeField(
        default=timezone.now,
        db_index=True,
        help_text="Record creation timestamp"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        db_index=True,
        help_text="Last update timestamp"
    )
    
    last_encounter_date = models.DateField(
        null=True,
        blank=True,
        help_text="Date of last clinical encounter"
    )
    
    # JSON field for additional FHIR extensions
    fhir_extensions = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional FHIR extensions"
    )
    
    # Notes field for clinical notes summary
    clinical_notes_summary = models.TextField(
        blank=True,
        help_text="Summary of clinical notes"
    )
    
    class Meta:
        """Model metadata."""
        db_table = 'patients'
        ordering = ['-updated_at', 'name_family', 'name_given']
        indexes = [
            models.Index(fields=['smoking_status', 'pack_years']),
            models.Index(fields=['has_lung_cancer', 'cancer_stage']),
            models.Index(fields=['birth_date', 'gender']),
            models.Index(fields=['ldct_eligible', 'ldct_last_date']),
            models.Index(fields=['source_dataset', 'data_quality_score']),
        ]
        verbose_name = 'Patient'
        verbose_name_plural = 'Patients'
    
    def __str__(self):
        """String representation."""
        name = f"{self.name_family}, {self.name_given}".strip(', ')
        return f"{name or 'Unknown'} ({self.fhir_id})"
    
    def get_full_name(self):
        """Get patient's full name."""
        parts = filter(None, [
            self.name_prefix,
            self.name_given,
            self.name_middle,
            self.name_family,
            self.name_suffix
        ])
        return ' '.join(parts)
    
    def calculate_age(self):
        """Calculate patient's age."""
        if not self.birth_date:
            return None
        
        today = timezone.now().date()
        if self.deceased_datetime:
            today = self.deceased_datetime.date()
        
        age = today.year - self.birth_date.year
        if today.month < self.birth_date.month or \
           (today.month == self.birth_date.month and today.day < self.birth_date.day):
            age -= 1
        return age
    
    def calculate_pack_years(self):
        """Calculate pack-years if not already set."""
        if self.cigarettes_per_day and self.smoking_start_date:
            packs_per_day = self.cigarettes_per_day / 20.0
            end_date = self.smoking_quit_date or timezone.now().date()
            years = (end_date - self.smoking_start_date).days / 365.25
            return round(packs_per_day * years, 1)
        return self.pack_years
    
    def check_ldct_eligibility(self):
        """
        Check LDCT screening eligibility per USPSTF guidelines.
        
        Criteria:
        - Age 50-80 years
        - 20+ pack-year smoking history
        - Current smoker or quit within past 15 years
        """
        age = self.calculate_age()
        if not age or age < 50 or age > 80:
            return False
        
        if not self.pack_years or self.pack_years < 20:
            return False
        
        if self.smoking_status == SmokingStatus.CURRENT:
            return True
        
        if self.smoking_status == SmokingStatus.FORMER and self.smoking_quit_date:
            years_since_quit = (timezone.now().date() - self.smoking_quit_date).days / 365.25
            return years_since_quit <= 15
        
        return False
    
    def save(self, *args, **kwargs):
        """Override save to update calculated fields."""
        # Update pack-years if not set
        if not self.pack_years:
            self.pack_years = self.calculate_pack_years()
        
        # Update LDCT eligibility
        self.ldct_eligible = self.check_ldct_eligibility()
        
        super().save(*args, **kwargs)


class PatientNote(models.Model):
    """
    Clinical notes associated with a patient.
    
    Stores unstructured text data from clinical encounters.
    """
    
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='notes'
    )
    
    note_type = models.CharField(
        max_length=50,
        db_index=True,
        help_text="Type of note (progress, discharge, radiology, etc.)"
    )
    
    note_date = models.DateTimeField(
        db_index=True,
        help_text="Date/time of note"
    )
    
    note_text = models.TextField(
        help_text="Full text of clinical note"
    )
    
    author_name = models.CharField(
        max_length=200,
        blank=True,
        help_text="Note author name"
    )
    
    author_role = models.CharField(
        max_length=100,
        blank=True,
        help_text="Note author role"
    )
    
    encounter_id = models.CharField(
        max_length=64,
        blank=True,
        db_index=True,
        help_text="Associated encounter ID"
    )
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        """Model metadata."""
        db_table = 'patient_notes'
        ordering = ['-note_date']
        indexes = [
            models.Index(fields=['patient', 'note_type', '-note_date']),
        ]
