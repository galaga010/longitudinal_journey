"""
Search models for lung cancer EHR platform.

Models for search history, saved cohorts, and query management.
IEC 62304 & 21 CFR 820 compliant.
"""

import uuid
from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.utils import timezone


class QueryType(models.TextChoices):
    """Type of query executed."""
    NATURAL_LANGUAGE = 'natural_language', 'Natural Language'
    STRUCTURED = 'structured', 'Structured Query'
    MCP = 'mcp', 'MCP Tool Query'
    API = 'api', 'API Query'
    EXPORT = 'export', 'Data Export'


class SearchHistory(models.Model):
    """
    Track all search queries performed by users.
    
    Maintains audit trail of data access for compliance.
    """
    
    # Primary identification
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Internal UUID for search"
    )
    
    # User association
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='search_history',
        db_index=True,
        help_text="User who performed search"
    )
    
    # Query details
    query_text = models.TextField(
        help_text="Original query text"
    )
    
    query_type = models.CharField(
        max_length=50,
        choices=QueryType.choices,
        db_index=True,
        help_text="Type of query"
    )
    
    # Natural language processing
    nlp_processed_query = models.TextField(
        blank=True,
        help_text="NLP-processed version of query"
    )
    
    detected_entities = models.JSONField(
        default=dict,
        blank=True,
        help_text="Entities detected in query"
    )
    
    # Structured query parameters
    parameters = models.JSONField(
        default=dict,
        blank=True,
        help_text="Query parameters"
    )
    
    filters = models.JSONField(
        default=dict,
        blank=True,
        help_text="Applied filters"
    )
    
    # SQL query (for audit)
    sql_query = models.TextField(
        blank=True,
        help_text="Generated SQL query"
    )
    
    # Results
    result_count = models.IntegerField(
        default=0,
        help_text="Number of results returned"
    )
    
    result_patient_ids = ArrayField(
        models.UUIDField(),
        blank=True,
        default=list,
        help_text="Patient IDs returned"
    )
    
    result_summary = models.JSONField(
        default=dict,
        blank=True,
        help_text="Summary statistics of results"
    )
    
    # Performance metrics
    execution_time_ms = models.IntegerField(
        null=True,
        blank=True,
        help_text="Query execution time in milliseconds"
    )
    
    embedding_time_ms = models.IntegerField(
        null=True,
        blank=True,
        help_text="Embedding generation time"
    )
    
    retrieval_time_ms = models.IntegerField(
        null=True,
        blank=True,
        help_text="Vector retrieval time"
    )
    
    # RAG context
    rag_context_used = models.BooleanField(
        default=False,
        help_text="Whether RAG was used"
    )
    
    retrieved_chunks = models.JSONField(
        default=list,
        blank=True,
        help_text="Document chunks retrieved"
    )
    
    # MCP details
    mcp_tool_used = models.CharField(
        max_length=100,
        blank=True,
        help_text="MCP tool used if applicable"
    )
    
    mcp_response = models.JSONField(
        default=dict,
        blank=True,
        help_text="MCP tool response"
    )
    
    # LLM details
    llm_model = models.CharField(
        max_length=100,
        blank=True,
        help_text="LLM model used"
    )
    
    llm_prompt = models.TextField(
        blank=True,
        help_text="Prompt sent to LLM"
    )
    
    llm_response = models.TextField(
        blank=True,
        help_text="LLM response"
    )
    
    # Session tracking
    session_id = models.CharField(
        max_length=128,
        blank=True,
        db_index=True,
        help_text="Session identifier"
    )
    
    parent_search = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='follow_up_searches',
        help_text="Parent search if this is a refinement"
    )
    
    # Source
    source_interface = models.CharField(
        max_length=50,
        default='web',
        help_text="Interface used (web, api, mcp)"
    )
    
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="IP address of request"
    )
    
    # Status
    is_successful = models.BooleanField(
        default=True,
        help_text="Whether query succeeded"
    )
    
    error_message = models.TextField(
        blank=True,
        help_text="Error message if failed"
    )
    
    # Metadata
    created_at = models.DateTimeField(
        default=timezone.now,
        db_index=True,
        help_text="Query timestamp"
    )
    
    class Meta:
        """Model metadata."""
        db_table = 'search_history'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['query_type', '-created_at']),
            models.Index(fields=['session_id', '-created_at']),
            models.Index(fields=['is_successful', 'result_count']),
        ]
        verbose_name = 'Search History'
        verbose_name_plural = 'Search History'
    
    def __str__(self):
        """String representation."""
        return f"{self.query_text[:50]}... by {self.user} ({self.result_count} results)"


class SavedCohort(models.Model):
    """
    Saved patient cohorts for research.
    
    Allows users to save and share query results.
    """
    
    # Primary identification
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Internal UUID for cohort"
    )
    
    # Owner
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='saved_cohorts',
        db_index=True,
        help_text="User who created cohort"
    )
    
    # Source search
    search = models.ForeignKey(
        SearchHistory,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='saved_cohorts',
        help_text="Source search query"
    )
    
    # Cohort details
    name = models.CharField(
        max_length=200,
        db_index=True,
        help_text="Cohort name"
    )
    
    description = models.TextField(
        blank=True,
        help_text="Cohort description"
    )
    
    # Inclusion/exclusion criteria
    inclusion_criteria = models.JSONField(
        default=dict,
        blank=True,
        help_text="Inclusion criteria"
    )
    
    exclusion_criteria = models.JSONField(
        default=dict,
        blank=True,
        help_text="Exclusion criteria"
    )
    
    # Cohort definition (for reproducibility)
    cohort_definition = models.JSONField(
        default=dict,
        help_text="Complete cohort definition"
    )
    
    query_sql = models.TextField(
        blank=True,
        help_text="SQL query that generates cohort"
    )
    
    # Patient data
    patient_ids = ArrayField(
        models.UUIDField(),
        default=list,
        help_text="Patient IDs in cohort"
    )
    
    patient_count = models.IntegerField(
        default=0,
        help_text="Number of patients"
    )
    
    # Statistics
    demographics_summary = models.JSONField(
        default=dict,
        blank=True,
        help_text="Demographics summary"
    )
    
    clinical_summary = models.JSONField(
        default=dict,
        blank=True,
        help_text="Clinical characteristics summary"
    )
    
    # Versioning
    version = models.IntegerField(
        default=1,
        help_text="Cohort version"
    )
    
    parent_cohort = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='derived_cohorts',
        help_text="Parent cohort if derived"
    )
    
    # Sharing
    is_public = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Whether cohort is public"
    )
    
    shared_with_users = models.ManyToManyField(
        'users.User',
        blank=True,
        related_name='shared_cohorts',
        help_text="Users cohort is shared with"
    )
    
    shared_with_organizations = ArrayField(
        models.CharField(max_length=200),
        blank=True,
        default=list,
        help_text="Organizations cohort is shared with"
    )
    
    # Tags
    tags = ArrayField(
        models.CharField(max_length=50),
        blank=True,
        default=list,
        db_index=True,
        help_text="Tags for categorization"
    )
    
    # Usage tracking
    access_count = models.IntegerField(
        default=0,
        help_text="Number of times accessed"
    )
    
    last_accessed = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last access time"
    )
    
    exported_count = models.IntegerField(
        default=0,
        help_text="Number of times exported"
    )
    
    # Clinical trial association
    clinical_trial_id = models.CharField(
        max_length=100,
        blank=True,
        db_index=True,
        help_text="Associated clinical trial ID"
    )
    
    # IRB approval
    irb_approved = models.BooleanField(
        default=False,
        help_text="IRB approved for use"
    )
    
    irb_number = models.CharField(
        max_length=100,
        blank=True,
        help_text="IRB approval number"
    )
    
    # Status
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Whether cohort is active"
    )
    
    is_locked = models.BooleanField(
        default=False,
        help_text="Whether cohort is locked from changes"
    )
    
    # Metadata
    created_at = models.DateTimeField(
        default=timezone.now,
        db_index=True,
        help_text="Creation timestamp"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Last update timestamp"
    )
    
    # Notes
    notes = models.TextField(
        blank=True,
        help_text="Additional notes"
    )
    
    class Meta:
        """Model metadata."""
        db_table = 'saved_cohorts'
        ordering = ['-updated_at', 'name']
        indexes = [
            models.Index(fields=['user', 'is_active', '-updated_at']),
            models.Index(fields=['is_public', '-patient_count']),
            models.Index(fields=['clinical_trial_id']),
            models.Index(fields=['tags']),
        ]
        verbose_name = 'Saved Cohort'
        verbose_name_plural = 'Saved Cohorts'
        unique_together = [['user', 'name', 'version']]
    
    def __str__(self):
        """String representation."""
        return f"{self.name} v{self.version} ({self.patient_count} patients)"
    
    def update_statistics(self):
        """Update cohort statistics."""
        from apps.patients.models import Patient
        
        patients = Patient.objects.filter(id__in=self.patient_ids)
        self.patient_count = patients.count()
        
        # Demographics summary
        self.demographics_summary = {
            'age_mean': patients.aggregate(models.Avg('birth_date'))['birth_date__avg'],
            'gender_distribution': dict(
                patients.values('gender').annotate(count=models.Count('id'))
                .values_list('gender', 'count')
            ),
            'smoker_distribution': dict(
                patients.values('smoking_status').annotate(count=models.Count('id'))
                .values_list('smoking_status', 'count')
            ),
        }
        
        # Clinical summary
        self.clinical_summary = {
            'lung_cancer_count': patients.filter(has_lung_cancer=True).count(),
            'ldct_eligible_count': patients.filter(ldct_eligible=True).count(),
            'avg_pack_years': patients.aggregate(models.Avg('pack_years'))['pack_years__avg'],
        }
        
        self.save(update_fields=[
            'patient_count',
            'demographics_summary',
            'clinical_summary',
            'updated_at'
        ])


class QueryTemplate(models.Model):
    """
    Reusable query templates.
    
    Allows saving and sharing common query patterns.
    """
    
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    
    name = models.CharField(
        max_length=200,
        db_index=True,
        help_text="Template name"
    )
    
    description = models.TextField(
        help_text="Template description"
    )
    
    category = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Template category"
    )
    
    # Query definition
    query_type = models.CharField(
        max_length=50,
        choices=QueryType.choices,
        help_text="Type of query"
    )
    
    template_text = models.TextField(
        help_text="Template query text with placeholders"
    )
    
    parameters_schema = models.JSONField(
        default=dict,
        help_text="Schema for template parameters"
    )
    
    default_parameters = models.JSONField(
        default=dict,
        blank=True,
        help_text="Default parameter values"
    )
    
    # Examples
    example_usage = models.TextField(
        blank=True,
        help_text="Example usage"
    )
    
    # Creator
    created_by = models.ForeignKey(
        'users.User',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='query_templates'
    )
    
    # Sharing
    is_public = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Whether template is public"
    )
    
    is_system = models.BooleanField(
        default=False,
        help_text="Whether this is a system template"
    )
    
    # Usage tracking
    usage_count = models.IntegerField(
        default=0,
        help_text="Number of times used"
    )
    
    # Tags
    tags = ArrayField(
        models.CharField(max_length=50),
        blank=True,
        default=list,
        help_text="Tags for categorization"
    )
    
    # Metadata
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        """Model metadata."""
        db_table = 'query_templates'
        ordering = ['category', 'name']
        indexes = [
            models.Index(fields=['category', 'is_public']),
            models.Index(fields=['tags']),
        ]
