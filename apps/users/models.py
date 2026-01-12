"""
User models for lung cancer EHR platform.

Custom user model with role-based access and audit trails.
IEC 62304 & 21 CFR 820 compliant.
"""

import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.contrib.postgres.fields import ArrayField
from django.utils import timezone


class UserRole(models.TextChoices):
    """User role choices."""
    ADMIN = 'admin', 'Administrator'
    RESEARCHER = 'researcher', 'Researcher'
    CLINICIAN = 'clinician', 'Clinician'
    DATA_SCIENTIST = 'data_scientist', 'Data Scientist'
    VIEWER = 'viewer', 'Viewer'


class UserManager(BaseUserManager):
    """Custom user manager."""
    
    def create_user(self, email, password=None, **extra_fields):
        """Create and save a regular user."""
        if not email:
            raise ValueError('Users must have an email address')
        
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        """Create and save a superuser."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', UserRole.ADMIN)
        extra_fields.setdefault('is_active', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom user model for authentication and authorization.
    
    Implements role-based access control and audit logging.
    """
    
    # Primary identification
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Internal UUID for user"
    )
    
    # Authentication
    email = models.EmailField(
        unique=True,
        db_index=True,
        help_text="Email address (used for login)"
    )
    
    # Profile information
    first_name = models.CharField(
        max_length=100,
        blank=True,
        help_text="First name"
    )
    
    last_name = models.CharField(
        max_length=100,
        blank=True,
        help_text="Last name"
    )
    
    title = models.CharField(
        max_length=50,
        blank=True,
        help_text="Professional title (Dr., Prof., etc.)"
    )
    
    # Organization
    organization = models.CharField(
        max_length=200,
        blank=True,
        db_index=True,
        help_text="Organization/Institution"
    )
    
    department = models.CharField(
        max_length=200,
        blank=True,
        help_text="Department"
    )
    
    # Contact
    phone = models.CharField(
        max_length=20,
        blank=True,
        help_text="Phone number"
    )
    
    # Role and permissions
    role = models.CharField(
        max_length=50,
        choices=UserRole.choices,
        default=UserRole.RESEARCHER,
        db_index=True,
        help_text="User role"
    )
    
    # Specific permissions
    can_export_data = models.BooleanField(
        default=False,
        help_text="Can export patient data"
    )
    
    can_view_pii = models.BooleanField(
        default=False,
        help_text="Can view personally identifiable information"
    )
    
    can_modify_data = models.BooleanField(
        default=False,
        help_text="Can modify patient data"
    )
    
    can_access_genomic_data = models.BooleanField(
        default=True,
        help_text="Can access genomic data"
    )
    
    # Data access restrictions
    allowed_datasets = ArrayField(
        models.CharField(max_length=100),
        blank=True,
        default=list,
        help_text="Datasets user can access (empty = all)"
    )
    
    max_records_per_query = models.IntegerField(
        default=1000,
        help_text="Maximum records returnable per query"
    )
    
    # Account status
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Is account active"
    )
    
    is_staff = models.BooleanField(
        default=False,
        help_text="Can access admin interface"
    )
    
    is_verified = models.BooleanField(
        default=False,
        help_text="Email verified"
    )
    
    # Security
    password_changed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last password change"
    )
    
    failed_login_attempts = models.IntegerField(
        default=0,
        help_text="Number of failed login attempts"
    )
    
    last_failed_login = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last failed login attempt"
    )
    
    account_locked_until = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Account locked until this time"
    )
    
    # Two-factor authentication
    two_factor_enabled = models.BooleanField(
        default=False,
        help_text="2FA enabled"
    )
    
    two_factor_secret = models.CharField(
        max_length=32,
        blank=True,
        help_text="2FA secret key"
    )
    
    # API access
    api_key_hash = models.CharField(
        max_length=128,
        blank=True,
        db_index=True,
        help_text="Hashed API key"
    )
    
    api_key_created_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="API key creation time"
    )
    
    # Usage tracking
    total_queries = models.IntegerField(
        default=0,
        help_text="Total queries performed"
    )
    
    total_records_accessed = models.IntegerField(
        default=0,
        help_text="Total records accessed"
    )
    
    last_activity = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last activity timestamp"
    )
    
    # Compliance and audit
    data_use_agreement_signed = models.BooleanField(
        default=False,
        help_text="Has signed data use agreement"
    )
    
    data_use_agreement_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Date of DUA signature"
    )
    
    irb_approval_number = models.CharField(
        max_length=100,
        blank=True,
        help_text="IRB approval number if applicable"
    )
    
    # Preferences
    preferred_timezone = models.CharField(
        max_length=50,
        default='UTC',
        help_text="Preferred timezone"
    )
    
    notification_preferences = models.JSONField(
        default=dict,
        blank=True,
        help_text="Notification preferences"
    )
    
    ui_preferences = models.JSONField(
        default=dict,
        blank=True,
        help_text="UI preferences"
    )
    
    # Metadata
    created_at = models.DateTimeField(
        default=timezone.now,
        db_index=True,
        help_text="Account creation timestamp"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Last update timestamp"
    )
    
    created_by = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='created_users',
        help_text="User who created this account"
    )
    
    # Notes
    admin_notes = models.TextField(
        blank=True,
        help_text="Administrative notes"
    )
    
    # Django requirements
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    
    objects = UserManager()
    
    class Meta:
        """Model metadata."""
        db_table = 'users'
        ordering = ['last_name', 'first_name']
        indexes = [
            models.Index(fields=['role', 'is_active']),
            models.Index(fields=['organization', 'department']),
            models.Index(fields=['api_key_hash']),
        ]
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        """String representation."""
        return f"{self.get_full_name()} ({self.email})"
    
    def get_full_name(self):
        """Get user's full name."""
        parts = filter(None, [self.title, self.first_name, self.last_name])
        return ' '.join(parts) or self.email
    
    def get_short_name(self):
        """Get user's short name."""
        return self.first_name or self.email.split('@')[0]
    
    def is_account_locked(self):
        """Check if account is locked."""
        if self.account_locked_until:
            return timezone.now() < self.account_locked_until
        return False
    
    def record_failed_login(self):
        """Record a failed login attempt."""
        self.failed_login_attempts += 1
        self.last_failed_login = timezone.now()
        
        # Lock account after 5 failed attempts
        if self.failed_login_attempts >= 5:
            self.account_locked_until = timezone.now() + timezone.timedelta(hours=1)
        
        self.save(update_fields=[
            'failed_login_attempts', 
            'last_failed_login', 
            'account_locked_until'
        ])
    
    def reset_failed_logins(self):
        """Reset failed login counter."""
        self.failed_login_attempts = 0
        self.last_failed_login = None
        self.account_locked_until = None
        self.save(update_fields=[
            'failed_login_attempts', 
            'last_failed_login', 
            'account_locked_until'
        ])
    
    def update_last_activity(self):
        """Update last activity timestamp."""
        self.last_activity = timezone.now()
        self.save(update_fields=['last_activity'])
    
    def has_dataset_access(self, dataset):
        """Check if user can access a specific dataset."""
        if not self.allowed_datasets:
            return True  # No restrictions
        return dataset in self.allowed_datasets


class AuditLog(models.Model):
    """
    Audit log for tracking user actions.
    
    Required for 21 CFR Part 11 compliance.
    """
    
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='audit_logs'
    )
    
    action = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Action performed"
    )
    
    resource_type = models.CharField(
        max_length=50,
        db_index=True,
        help_text="Type of resource accessed"
    )
    
    resource_id = models.CharField(
        max_length=100,
        help_text="ID of resource accessed"
    )
    
    details = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional details"
    )
    
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="IP address of request"
    )
    
    user_agent = models.TextField(
        blank=True,
        help_text="User agent string"
    )
    
    timestamp = models.DateTimeField(
        default=timezone.now,
        db_index=True
    )
    
    class Meta:
        """Model metadata."""
        db_table = 'audit_logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', '-timestamp']),
            models.Index(fields=['action', '-timestamp']),
            models.Index(fields=['resource_type', 'resource_id']),
        ]


class Session(models.Model):
    """
    User session tracking.
    """
    
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sessions'
    )
    
    session_key = models.CharField(
        max_length=128,
        unique=True,
        db_index=True
    )
    
    ip_address = models.GenericIPAddressField()
    
    user_agent = models.TextField(blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    last_activity = models.DateTimeField(default=timezone.now)
    
    expires_at = models.DateTimeField()
    
    is_active = models.BooleanField(default=True)
    
    class Meta:
        """Model metadata."""
        db_table = 'user_sessions'
        ordering = ['-last_activity']
        indexes = [
            models.Index(fields=['user', 'is_active', '-last_activity']),
            models.Index(fields=['session_key']),
            models.Index(fields=['expires_at']),
        ]
