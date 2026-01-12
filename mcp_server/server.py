"""
MCP Server for Lung Cancer EHR Platform

Provides tools for LLMs to query and analyze clinical data.
"""

import os
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
import json
from datetime import datetime, date
from decimal import Decimal

# Add parent directory to path for Django imports
sys.path.append(str(Path(__file__).parent.parent))

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
import django
django.setup()

from fastmcp import FastMCP
from pydantic import BaseModel, Field

# Import Django models
from apps.patients.models import Patient, PatientNote
from apps.conditions.models import Condition
from apps.observations.models import Observation
from apps.procedures.models import Procedure
from apps.search.models import SearchHistory, SavedCohort

# Initialize MCP server
mcp = FastMCP("Lung Cancer EHR Intelligence")


# ========================
# Tool Parameter Models
# ========================

class PatientSearchParams(BaseModel):
    """Parameters for patient search."""
    query: Optional[str] = Field(None, description="Natural language search query")
    smoking_status: Optional[str] = Field(None, description="Filter by smoking status: never, former, current")
    min_pack_years: Optional[float] = Field(None, description="Minimum pack-years of smoking")
    max_pack_years: Optional[float] = Field(None, description="Maximum pack-years of smoking")
    has_lung_cancer: Optional[bool] = Field(None, description="Filter patients with lung cancer diagnosis")
    cancer_stage: Optional[str] = Field(None, description="Filter by cancer stage")
    ldct_eligible: Optional[bool] = Field(None, description="Filter LDCT-eligible patients")
    min_age: Optional[int] = Field(None, description="Minimum age in years")
    max_age: Optional[int] = Field(None, description="Maximum age in years")
    gender: Optional[str] = Field(None, description="Filter by gender: male, female, other")
    limit: int = Field(20, description="Maximum number of results to return")


class CohortBuilderParams(BaseModel):
    """Parameters for building patient cohorts."""
    name: str = Field(..., description="Name for the cohort")
    description: Optional[str] = Field(None, description="Description of the cohort")
    inclusion_diagnoses: Optional[List[str]] = Field(None, description="ICD-10 codes to include")
    exclusion_diagnoses: Optional[List[str]] = Field(None, description="ICD-10 codes to exclude")
    min_ldct_scans: Optional[int] = Field(None, description="Minimum number of LDCT scans")
    smoking_history_required: bool = Field(False, description="Require documented smoking history")
    in_clinical_trial: Optional[bool] = Field(None, description="Filter by clinical trial enrollment")
    save_cohort: bool = Field(False, description="Save the cohort for future use")


class StatisticsParams(BaseModel):
    """Parameters for statistical analysis."""
    patient_ids: Optional[List[str]] = Field(None, description="Specific patient IDs to analyze")
    cohort_id: Optional[str] = Field(None, description="Saved cohort ID to analyze")
    metrics: List[str] = Field(
        default=["demographics", "smoking", "cancer", "screening"],
        description="Metrics to calculate"
    )


class DocumentRetrievalParams(BaseModel):
    """Parameters for document retrieval."""
    patient_id: str = Field(..., description="Patient ID")
    document_types: Optional[List[str]] = Field(
        None,
        description="Types of documents to retrieve: notes, conditions, observations, procedures"
    )
    date_from: Optional[str] = Field(None, description="Start date (YYYY-MM-DD)")
    date_to: Optional[str] = Field(None, description="End date (YYYY-MM-DD)")
    keywords: Optional[List[str]] = Field(None, description="Keywords to search for in documents")


class TimelineParams(BaseModel):
    """Parameters for patient timeline generation."""
    patient_id: str = Field(..., description="Patient ID")
    include_conditions: bool = Field(True, description="Include diagnoses")
    include_procedures: bool = Field(True, description="Include procedures")
    include_observations: bool = Field(True, description="Include lab results and observations")
    include_notes: bool = Field(False, description="Include clinical notes")


# ========================
# Helper Functions
# ========================

def serialize_model(obj):
    """Serialize Django model instance to dict."""
    if obj is None:
        return None
    
    result = {}
    for field in obj._meta.fields:
        value = getattr(obj, field.name)
        if isinstance(value, (datetime, date)):
            value = value.isoformat()
        elif isinstance(value, Decimal):
            value = float(value)
        elif hasattr(value, 'id'):  # Foreign key
            value = str(value.id)
        result[field.name] = value
    return result


def calculate_age(birth_date):
    """Calculate age from birth date."""
    if not birth_date:
        return None
    today = date.today()
    age = today.year - birth_date.year
    if today.month < birth_date.month or (today.month == birth_date.month and today.day < birth_date.day):
        age -= 1
    return age


# ========================
# MCP Tool Implementations
# ========================

@mcp.tool()
def search_patients(params: PatientSearchParams) -> Dict[str, Any]:
    """
    Search for patients based on clinical criteria.
    
    This tool allows searching for patients using various filters including
    smoking history, cancer diagnosis, LDCT eligibility, and demographics.
    """
    try:
        # Start with all patients
        queryset = Patient.objects.all()
        
        # Apply filters
        if params.smoking_status:
            queryset = queryset.filter(smoking_status=params.smoking_status)
        
        if params.min_pack_years is not None:
            queryset = queryset.filter(pack_years__gte=params.min_pack_years)
        
        if params.max_pack_years is not None:
            queryset = queryset.filter(pack_years__lte=params.max_pack_years)
        
        if params.has_lung_cancer is not None:
            queryset = queryset.filter(has_lung_cancer=params.has_lung_cancer)
        
        if params.cancer_stage:
            queryset = queryset.filter(cancer_stage=params.cancer_stage)
        
        if params.ldct_eligible is not None:
            queryset = queryset.filter(ldct_eligible=params.ldct_eligible)
        
        if params.gender:
            queryset = queryset.filter(gender=params.gender)
        
        # Age filtering
        if params.min_age is not None or params.max_age is not None:
            patients_with_age = []
            for patient in queryset:
                age = patient.calculate_age()
                if age is not None:
                    if params.min_age and age < params.min_age:
                        continue
                    if params.max_age and age > params.max_age:
                        continue
                    patients_with_age.append(patient.id)
            queryset = queryset.filter(id__in=patients_with_age)
        
        # Natural language query (simplified - would use embeddings in production)
        if params.query:
            from django.db.models import Q
            q_filter = (
                Q(clinical_notes_summary__icontains=params.query) |
                Q(conditions__code_display__icontains=params.query) |
                Q(observations__code_display__icontains=params.query)
            )
            queryset = queryset.filter(q_filter).distinct()
        
        # Limit results
        patients = queryset[:params.limit]
        
        # Serialize results
        results = []
        for patient in patients:
            patient_data = {
                'id': str(patient.id),
                'name': patient.get_full_name(),
                'age': patient.calculate_age(),
                'gender': patient.gender,
                'smoking_status': patient.smoking_status,
                'pack_years': float(patient.pack_years) if patient.pack_years else None,
                'has_lung_cancer': patient.has_lung_cancer,
                'cancer_stage': patient.cancer_stage,
                'ldct_eligible': patient.ldct_eligible,
                'last_ldct_date': patient.ldct_last_date.isoformat() if patient.ldct_last_date else None,
                'lung_rads_category': patient.lung_rads_category,
            }
            results.append(patient_data)
        
        return {
            'success': True,
            'count': len(results),
            'patients': results,
            'total_matches': queryset.count()
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


@mcp.tool()
def build_cohort(params: CohortBuilderParams) -> Dict[str, Any]:
    """
    Build a patient cohort based on inclusion/exclusion criteria.
    
    This tool creates cohorts for research by applying complex filters
    including diagnoses, procedures, and clinical characteristics.
    """
    try:
        # Start with all patients
        queryset = Patient.objects.all()
        
        # Apply inclusion diagnoses
        if params.inclusion_diagnoses:
            condition_patients = Condition.objects.filter(
                code_value__in=params.inclusion_diagnoses
            ).values_list('patient_id', flat=True).distinct()
            queryset = queryset.filter(id__in=condition_patients)
        
        # Apply exclusion diagnoses
        if params.exclusion_diagnoses:
            exclude_patients = Condition.objects.filter(
                code_value__in=params.exclusion_diagnoses
            ).values_list('patient_id', flat=True).distinct()
            queryset = queryset.exclude(id__in=exclude_patients)
        
        # Filter by LDCT scan count
        if params.min_ldct_scans:
            from django.db.models import Count
            ldct_patients = Observation.objects.filter(
                is_ldct_result=True
            ).values('patient_id').annotate(
                scan_count=Count('id')
            ).filter(scan_count__gte=params.min_ldct_scans).values_list('patient_id', flat=True)
            queryset = queryset.filter(id__in=ldct_patients)
        
        # Require smoking history
        if params.smoking_history_required:
            queryset = queryset.exclude(smoking_status='unknown').exclude(pack_years__isnull=True)
        
        # Clinical trial enrollment
        if params.in_clinical_trial is not None:
            queryset = queryset.filter(in_clinical_trial=params.in_clinical_trial)
        
        # Get patient IDs
        patient_ids = list(queryset.values_list('id', flat=True))
        
        # Calculate statistics
        total_count = len(patient_ids)
        
        stats = {
            'total_patients': total_count,
            'smoking_distribution': dict(
                queryset.values('smoking_status').annotate(
                    count=models.Count('id')
                ).values_list('smoking_status', 'count')
            ),
            'cancer_patients': queryset.filter(has_lung_cancer=True).count(),
            'ldct_eligible': queryset.filter(ldct_eligible=True).count(),
            'avg_age': None,
            'gender_distribution': dict(
                queryset.values('gender').annotate(
                    count=models.Count('id')
                ).values_list('gender', 'count')
            )
        }
        
        # Calculate average age
        ages = [p.calculate_age() for p in queryset[:100] if p.calculate_age()]
        if ages:
            stats['avg_age'] = sum(ages) / len(ages)
        
        result = {
            'success': True,
            'cohort_name': params.name,
            'description': params.description,
            'patient_count': total_count,
            'patient_ids': [str(pid) for pid in patient_ids[:100]],  # First 100 for response
            'statistics': stats
        }
        
        # Save cohort if requested
        if params.save_cohort:
            # Note: In production, we'd get the actual user from context
            cohort = SavedCohort.objects.create(
                name=params.name,
                description=params.description or '',
                patient_ids=patient_ids,
                patient_count=total_count,
                inclusion_criteria={'diagnoses': params.inclusion_diagnoses or []},
                exclusion_criteria={'diagnoses': params.exclusion_diagnoses or []},
                demographics_summary=stats
            )
            result['cohort_id'] = str(cohort.id)
            result['message'] = f"Cohort saved with ID: {cohort.id}"
        
        return result
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


@mcp.tool()
def get_statistics(params: StatisticsParams) -> Dict[str, Any]:
    """
    Calculate statistics for a patient population.
    
    This tool provides demographic and clinical statistics for
    specified patients or saved cohorts.
    """
    try:
        # Get patients to analyze
        if params.cohort_id:
            cohort = SavedCohort.objects.get(id=params.cohort_id)
            patient_ids = cohort.patient_ids
        elif params.patient_ids:
            patient_ids = params.patient_ids
        else:
            # Default to all patients
            patient_ids = Patient.objects.values_list('id', flat=True)[:1000]
        
        patients = Patient.objects.filter(id__in=patient_ids)
        
        statistics = {
            'patient_count': patients.count(),
            'metrics': {}
        }
        
        # Demographics metrics
        if 'demographics' in params.metrics:
            ages = [p.calculate_age() for p in patients if p.calculate_age()]
            statistics['metrics']['demographics'] = {
                'avg_age': sum(ages) / len(ages) if ages else None,
                'min_age': min(ages) if ages else None,
                'max_age': max(ages) if ages else None,
                'gender_distribution': dict(
                    patients.values('gender').annotate(
                        count=models.Count('id')
                    ).values_list('gender', 'count')
                ),
                'race_distribution': dict(
                    patients.exclude(race='').values('race').annotate(
                        count=models.Count('id')
                    ).values_list('race', 'count')
                )
            }
        
        # Smoking metrics
        if 'smoking' in params.metrics:
            smoking_patients = patients.exclude(smoking_status='unknown')
            pack_years_values = list(
                smoking_patients.exclude(pack_years__isnull=True)
                .values_list('pack_years', flat=True)
            )
            
            statistics['metrics']['smoking'] = {
                'smoking_status_distribution': dict(
                    patients.values('smoking_status').annotate(
                        count=models.Count('id')
                    ).values_list('smoking_status', 'count')
                ),
                'avg_pack_years': float(sum(pack_years_values)) / len(pack_years_values) if pack_years_values else None,
                'median_pack_years': float(sorted(pack_years_values)[len(pack_years_values)//2]) if pack_years_values else None,
                'current_smokers': patients.filter(smoking_status='current').count(),
                'former_smokers': patients.filter(smoking_status='former').count(),
                'never_smokers': patients.filter(smoking_status='never').count()
            }
        
        # Cancer metrics
        if 'cancer' in params.metrics:
            cancer_patients = patients.filter(has_lung_cancer=True)
            statistics['metrics']['cancer'] = {
                'total_cancer_patients': cancer_patients.count(),
                'cancer_prevalence': cancer_patients.count() / patients.count() if patients.count() > 0 else 0,
                'stage_distribution': dict(
                    cancer_patients.exclude(cancer_stage='').values('cancer_stage').annotate(
                        count=models.Count('id')
                    ).values_list('cancer_stage', 'count')
                ),
                'histology_distribution': dict(
                    cancer_patients.exclude(cancer_histology='').values('cancer_histology').annotate(
                        count=models.Count('id')
                    ).values_list('cancer_histology', 'count')[:10]  # Top 10
                )
            }
        
        # Screening metrics
        if 'screening' in params.metrics:
            statistics['metrics']['screening'] = {
                'ldct_eligible': patients.filter(ldct_eligible=True).count(),
                'ldct_completed': patients.exclude(ldct_last_date__isnull=True).count(),
                'lung_rads_distribution': dict(
                    patients.exclude(lung_rads_category='').values('lung_rads_category').annotate(
                        count=models.Count('id')
                    ).values_list('lung_rads_category', 'count')
                )
            }
        
        return {
            'success': True,
            'statistics': statistics
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


@mcp.tool()
def retrieve_documents(params: DocumentRetrievalParams) -> Dict[str, Any]:
    """
    Retrieve clinical documents for a patient.
    
    This tool fetches various types of clinical documentation including
    notes, conditions, observations, and procedures.
    """
    try:
        patient = Patient.objects.get(id=params.patient_id)
        documents = {
            'patient': {
                'id': str(patient.id),
                'name': patient.get_full_name(),
                'age': patient.calculate_age()
            },
            'documents': {}
        }
        
        # Parse dates if provided
        date_from = datetime.strptime(params.date_from, '%Y-%m-%d').date() if params.date_from else None
        date_to = datetime.strptime(params.date_to, '%Y-%m-%d').date() if params.date_to else None
        
        # Retrieve clinical notes
        if not params.document_types or 'notes' in params.document_types:
            notes_query = PatientNote.objects.filter(patient=patient)
            if date_from:
                notes_query = notes_query.filter(note_date__gte=date_from)
            if date_to:
                notes_query = notes_query.filter(note_date__lte=date_to)
            if params.keywords:
                from django.db.models import Q
                keyword_filter = Q()
                for keyword in params.keywords:
                    keyword_filter |= Q(note_text__icontains=keyword)
                notes_query = notes_query.filter(keyword_filter)
            
            notes = []
            for note in notes_query[:20]:
                notes.append({
                    'id': str(note.id),
                    'type': note.note_type,
                    'date': note.note_date.isoformat(),
                    'author': note.author_name,
                    'text': note.note_text[:500] + '...' if len(note.note_text) > 500 else note.note_text
                })
            documents['documents']['notes'] = notes
        
        # Retrieve conditions
        if not params.document_types or 'conditions' in params.document_types:
            conditions_query = Condition.objects.filter(patient=patient)
            if date_from:
                conditions_query = conditions_query.filter(recorded_date__gte=date_from)
            if date_to:
                conditions_query = conditions_query.filter(recorded_date__lte=date_to)
            
            conditions = []
            for condition in conditions_query[:20]:
                conditions.append({
                    'id': str(condition.id),
                    'code': condition.code_value,
                    'description': condition.code_display,
                    'status': condition.clinical_status,
                    'onset_date': condition.onset_datetime.isoformat() if condition.onset_datetime else None,
                    'recorded_date': condition.recorded_date.isoformat()
                })
            documents['documents']['conditions'] = conditions
        
        # Retrieve observations
        if not params.document_types or 'observations' in params.document_types:
            obs_query = Observation.objects.filter(patient=patient)
            if date_from:
                obs_query = obs_query.filter(effective_datetime__date__gte=date_from)
            if date_to:
                obs_query = obs_query.filter(effective_datetime__date__lte=date_to)
            
            observations = []
            for obs in obs_query[:20]:
                observations.append({
                    'id': str(obs.id),
                    'type': obs.category,
                    'code': obs.code_value,
                    'description': obs.code_display,
                    'value': obs.get_display_value(),
                    'date': obs.effective_datetime.isoformat(),
                    'is_abnormal': obs.is_abnormal()
                })
            documents['documents']['observations'] = observations
        
        # Retrieve procedures
        if not params.document_types or 'procedures' in params.document_types:
            proc_query = Procedure.objects.filter(patient=patient)
            if date_from:
                proc_query = proc_query.filter(performed_datetime__date__gte=date_from)
            if date_to:
                proc_query = proc_query.filter(performed_datetime__date__lte=date_to)
            
            procedures = []
            for proc in proc_query[:20]:
                procedures.append({
                    'id': str(proc.id),
                    'code': proc.code_value,
                    'description': proc.code_display,
                    'status': proc.status,
                    'date': proc.performed_datetime.isoformat() if proc.performed_datetime else None
                })
            documents['documents']['procedures'] = procedures
        
        return {
            'success': True,
            'documents': documents
        }
    
    except Patient.DoesNotExist:
        return {
            'success': False,
            'error': f"Patient with ID {params.patient_id} not found"
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


@mcp.tool()
def generate_patient_timeline(params: TimelineParams) -> Dict[str, Any]:
    """
    Generate a chronological timeline of patient events.
    
    This tool creates a unified timeline showing the progression
    of a patient's clinical history.
    """
    try:
        patient = Patient.objects.get(id=params.patient_id)
        
        timeline_events = []
        
        # Add birth event
        if patient.birth_date:
            timeline_events.append({
                'date': patient.birth_date.isoformat(),
                'type': 'demographic',
                'event': 'Birth',
                'details': f"Patient born"
            })
        
        # Add smoking history
        if patient.smoking_start_date:
            timeline_events.append({
                'date': patient.smoking_start_date.isoformat(),
                'type': 'social_history',
                'event': 'Started smoking',
                'details': f"Began smoking"
            })
        
        if patient.smoking_quit_date:
            timeline_events.append({
                'date': patient.smoking_quit_date.isoformat(),
                'type': 'social_history',
                'event': 'Quit smoking',
                'details': f"Quit smoking after {patient.pack_years} pack-years"
            })
        
        # Add conditions
        if params.include_conditions:
            for condition in Condition.objects.filter(patient=patient).order_by('onset_datetime'):
                event_date = condition.onset_datetime or condition.recorded_date
                if event_date:
                    timeline_events.append({
                        'date': event_date.isoformat() if hasattr(event_date, 'isoformat') else str(event_date),
                        'type': 'diagnosis',
                        'event': condition.code_display,
                        'details': f"Status: {condition.clinical_status}",
                        'is_cancer': condition.is_lung_cancer,
                        'stage': condition.cancer_stage if condition.is_lung_cancer else None
                    })
        
        # Add procedures
        if params.include_procedures:
            for procedure in Procedure.objects.filter(patient=patient).order_by('performed_datetime'):
                if procedure.performed_datetime:
                    timeline_events.append({
                        'date': procedure.performed_datetime.isoformat(),
                        'type': 'procedure',
                        'event': procedure.code_display,
                        'details': f"Status: {procedure.status}"
                    })
        
        # Add key observations (LDCT scans, biomarkers)
        if params.include_observations:
            # LDCT scans
            for obs in Observation.objects.filter(
                patient=patient,
                is_ldct_result=True
            ).order_by('effective_datetime'):
                timeline_events.append({
                    'date': obs.effective_datetime.isoformat(),
                    'type': 'imaging',
                    'event': 'LDCT Scan',
                    'details': f"Lung-RADS: {obs.lung_rads_category or 'N/A'}"
                })
            
            # Key lab results
            for obs in Observation.objects.filter(
                patient=patient,
                is_biomarker=True
            ).order_by('effective_datetime')[:10]:
                timeline_events.append({
                    'date': obs.effective_datetime.isoformat(),
                    'type': 'lab',
                    'event': obs.code_display,
                    'details': obs.get_display_value()
                })
        
        # Add notes milestones
        if params.include_notes:
            for note in PatientNote.objects.filter(patient=patient).order_by('note_date')[:5]:
                timeline_events.append({
                    'date': note.note_date.isoformat(),
                    'type': 'note',
                    'event': f"{note.note_type} Note",
                    'details': note.note_text[:100] + '...'
                })
        
        # Sort timeline by date
        timeline_events.sort(key=lambda x: x['date'])
        
        return {
            'success': True,
            'patient': {
                'id': str(patient.id),
                'name': patient.get_full_name(),
                'age': patient.calculate_age(),
                'smoking_status': patient.smoking_status,
                'has_cancer': patient.has_lung_cancer
            },
            'timeline': timeline_events,
            'event_count': len(timeline_events)
        }
    
    except Patient.DoesNotExist:
        return {
            'success': False,
            'error': f"Patient with ID {params.patient_id} not found"
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


# ========================
# Run the MCP Server
# ========================

if __name__ == "__main__":
    # Configure server
    port = int(os.getenv('MCP_SERVER_PORT', 8002))
    host = os.getenv('MCP_SERVER_HOST', 'localhost')
    
    print(f"""
    ╔════════════════════════════════════════════════╗
    ║   Lung Cancer EHR MCP Server                  ║
    ║   Ready for LLM connections                   ║
    ╠════════════════════════════════════════════════╣
    ║   Available Tools:                             ║
    ║   - search_patients                            ║
    ║   - build_cohort                               ║
    ║   - get_statistics                             ║
    ║   - retrieve_documents                         ║
    ║   - generate_patient_timeline                  ║
    ╚════════════════════════════════════════════════╝
    
    Server running at: http://{host}:{port}
    """)
    
    # Run server using FastMCP's built-in runner (version without host/port params)
    mcp.run()
