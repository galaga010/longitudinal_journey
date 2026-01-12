"""
MCP Server for LLM integration with lung cancer EHR data.

REQ-TRACE: REQ-004 - Has MCP that can quickly access the data
REQ-TRACE: REQ-005 - Allow Claude or similar LLM to interpret prompts

This MCP server provides tools for:
- Searching patients by criteria
- Building cohorts
- Retrieving patient details
- Getting statistics
"""

import os
import sys
import json
from typing import Optional, List, Dict, Any
from datetime import date, timedelta
from decimal import Decimal

# Add project root to path for Django imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')

import django
django.setup()

from fastmcp import FastMCP
from django.db.models import Q, Count, Avg

from apps.patients.models import Patient
from apps.conditions.models import Condition
from apps.observations.models import Observation

# Create the MCP server
mcp = FastMCP(
    name="lung-cancer-ehr",
    description="MCP server for querying lung cancer clinical data"
)


@mcp.tool()
def search_patients(
    query: Optional[str] = None,
    smoking_status: Optional[str] = None,
    min_pack_years: Optional[float] = None,
    max_pack_years: Optional[float] = None,
    min_age: Optional[int] = None,
    max_age: Optional[int] = None,
    gender: Optional[str] = None,
    state: Optional[str] = None,
    has_lung_cancer: Optional[bool] = None,
    has_ldct: Optional[bool] = None,
    high_risk_only: Optional[bool] = None,
    limit: int = 20
) -> Dict[str, Any]:
    """
    Search for patients matching specified criteria.
    
    Args:
        query: Natural language search terms (searches names, states)
        smoking_status: Filter by smoking status ('current', 'former', 'never')
        min_pack_years: Minimum pack-years of smoking
        max_pack_years: Maximum pack-years of smoking
        min_age: Minimum patient age
        max_age: Maximum patient age
        gender: Filter by gender ('male', 'female')
        state: Filter by state (e.g., 'Massachusetts')
        has_lung_cancer: If True, only return patients with lung cancer diagnosis
        has_ldct: If True, only return patients with LDCT screening results
        high_risk_only: If True, only return patients meeting LDCT screening criteria
        limit: Maximum number of results (default 20)
    
    Returns:
        Dictionary with matching patients and search metadata
    """
    queryset = Patient.objects.all()
    
    # Apply text search
    if query:
        queryset = queryset.filter(
            Q(name_given__icontains=query) |
            Q(name_family__icontains=query) |
            Q(address_state__icontains=query)
        )
    
    # Smoking filters
    if smoking_status:
        queryset = queryset.filter(smoking_status=smoking_status)
    
    if min_pack_years is not None:
        queryset = queryset.filter(pack_years__gte=min_pack_years)
    
    if max_pack_years is not None:
        queryset = queryset.filter(pack_years__lte=max_pack_years)
    
    # Age filters
    today = date.today()
    if min_age is not None:
        max_birth = today - timedelta(days=min_age * 365)
        queryset = queryset.filter(birth_date__lte=max_birth)
    
    if max_age is not None:
        min_birth = today - timedelta(days=max_age * 365)
        queryset = queryset.filter(birth_date__gte=min_birth)
    
    # Demographics
    if gender:
        queryset = queryset.filter(gender=gender)
    
    if state:
        queryset = queryset.filter(address_state__iexact=state)
    
    # Clinical filters
    if has_lung_cancer:
        queryset = queryset.filter(conditions__is_lung_cancer=True).distinct()
    
    if has_ldct:
        queryset = queryset.filter(observations__is_ldct_result=True).distinct()
    
    # High-risk filter (LDCT screening criteria)
    if high_risk_only:
        max_birth = today - timedelta(days=50 * 365)
        min_birth = today - timedelta(days=80 * 365)
        queryset = queryset.filter(
            birth_date__gte=min_birth,
            birth_date__lte=max_birth,
            smoking_status__in=['current', 'former'],
            pack_years__gte=20
        )
    
    # Order by pack-years (highest risk first)
    queryset = queryset.order_by('-pack_years', '-created_at')[:limit]
    
    # Format results
    results = []
    for patient in queryset:
        results.append({
            'id': str(patient.id),
            'name': patient.full_name,
            'age': patient.age,
            'gender': patient.gender,
            'smoking_status': patient.smoking_status,
            'pack_years': float(patient.pack_years) if patient.pack_years else None,
            'state': patient.address_state,
            'is_high_risk': patient.is_high_risk_smoker,
            'deceased': patient.deceased_boolean,
        })
    
    return {
        'count': len(results),
        'patients': results,
        'query_params': {
            'query': query,
            'smoking_status': smoking_status,
            'min_pack_years': min_pack_years,
            'min_age': min_age,
            'max_age': max_age,
            'has_lung_cancer': has_lung_cancer,
        }
    }


@mcp.tool()
def get_patient_details(patient_id: str) -> Dict[str, Any]:
    """
    Get detailed information about a specific patient.
    
    Args:
        patient_id: The UUID of the patient
    
    Returns:
        Complete patient record including conditions and observations
    """
    try:
        patient = Patient.objects.get(id=patient_id)
    except Patient.DoesNotExist:
        return {'error': f'Patient {patient_id} not found'}
    
    # Get conditions
    conditions = []
    for c in patient.conditions.all().order_by('-onset_datetime')[:20]:
        conditions.append({
            'code': c.code_value,
            'display': c.code_display,
            'status': c.clinical_status,
            'is_lung_cancer': c.is_lung_cancer,
            'cancer_stage': c.cancer_stage,
            'onset': c.onset_datetime.isoformat() if c.onset_datetime else None,
        })
    
    # Get LDCT results
    ldct_results = []
    for o in patient.observations.filter(is_ldct_result=True).order_by('-effective_datetime')[:10]:
        ldct_results.append({
            'date': o.effective_datetime.isoformat() if o.effective_datetime else None,
            'lung_rads': o.lung_rads_category,
            'nodule_size_mm': float(o.nodule_size_mm) if o.nodule_size_mm else None,
        })
    
    # Get recent observations
    recent_obs = []
    for o in patient.observations.exclude(is_ldct_result=True).order_by('-effective_datetime')[:10]:
        recent_obs.append({
            'code': o.code_value,
            'display': o.code_display,
            'value': f"{o.value_quantity} {o.value_unit}" if o.value_quantity else o.value_string,
            'date': o.effective_datetime.isoformat() if o.effective_datetime else None,
        })
    
    return {
        'id': str(patient.id),
        'fhir_id': patient.fhir_id,
        'name': patient.full_name,
        'birth_date': patient.birth_date.isoformat() if patient.birth_date else None,
        'age': patient.age,
        'gender': patient.gender,
        'deceased': patient.deceased_boolean,
        'address': {
            'city': patient.address_city,
            'state': patient.address_state,
            'postal_code': patient.address_postal_code,
        },
        'smoking': {
            'status': patient.smoking_status,
            'pack_years': float(patient.pack_years) if patient.pack_years else None,
            'start_date': patient.smoking_start_date.isoformat() if patient.smoking_start_date else None,
            'quit_date': patient.smoking_quit_date.isoformat() if patient.smoking_quit_date else None,
        },
        'is_high_risk': patient.is_high_risk_smoker,
        'conditions': conditions,
        'ldct_results': ldct_results,
        'recent_observations': recent_obs,
    }


@mcp.tool()
def get_cohort_statistics(
    smoking_status: Optional[str] = None,
    has_lung_cancer: Optional[bool] = None,
    min_pack_years: Optional[float] = None,
    min_age: Optional[int] = None,
    max_age: Optional[int] = None
) -> Dict[str, Any]:
    """
    Get statistical summary for a patient cohort.
    
    Args:
        smoking_status: Filter by smoking status
        has_lung_cancer: Filter by lung cancer diagnosis
        min_pack_years: Minimum pack-years
        min_age: Minimum age
        max_age: Maximum age
    
    Returns:
        Statistical summary including counts, distributions, etc.
    """
    queryset = Patient.objects.all()
    
    if smoking_status:
        queryset = queryset.filter(smoking_status=smoking_status)
    
    if has_lung_cancer:
        queryset = queryset.filter(conditions__is_lung_cancer=True).distinct()
    
    if min_pack_years is not None:
        queryset = queryset.filter(pack_years__gte=min_pack_years)
    
    today = date.today()
    if min_age is not None:
        max_birth = today - timedelta(days=min_age * 365)
        queryset = queryset.filter(birth_date__lte=max_birth)
    
    if max_age is not None:
        min_birth = today - timedelta(days=max_age * 365)
        queryset = queryset.filter(birth_date__gte=min_birth)
    
    total = queryset.count()
    
    # Gender distribution
    gender_dist = dict(queryset.values_list('gender').annotate(count=Count('id')))
    
    # Smoking status distribution
    smoking_dist = dict(queryset.values_list('smoking_status').annotate(count=Count('id')))
    
    # Average pack-years
    avg_pack_years = queryset.filter(pack_years__isnull=False).aggregate(avg=Avg('pack_years'))['avg']
    
    # Lung cancer count
    lung_cancer_count = queryset.filter(conditions__is_lung_cancer=True).distinct().count()
    
    # LDCT screening count
    ldct_count = queryset.filter(observations__is_ldct_result=True).distinct().count()
    
    # High-risk count
    max_birth = today - timedelta(days=50 * 365)
    min_birth = today - timedelta(days=80 * 365)
    high_risk_count = queryset.filter(
        birth_date__gte=min_birth,
        birth_date__lte=max_birth,
        smoking_status__in=['current', 'former'],
        pack_years__gte=20
    ).count()
    
    return {
        'total_patients': total,
        'gender_distribution': gender_dist,
        'smoking_distribution': smoking_dist,
        'average_pack_years': round(float(avg_pack_years), 1) if avg_pack_years else None,
        'lung_cancer_patients': lung_cancer_count,
        'ldct_screened_patients': ldct_count,
        'high_risk_patients': high_risk_count,
        'lung_cancer_rate': round(lung_cancer_count / total * 100, 2) if total > 0 else 0,
    }


@mcp.tool()
def get_lung_cancer_stages() -> Dict[str, Any]:
    """
    Get distribution of lung cancer stages in the database.
    
    Returns:
        Count of patients by cancer stage and histology type
    """
    # Stage distribution
    stage_dist = dict(
        Condition.objects.filter(
            is_lung_cancer=True,
            cancer_stage__isnull=False
        ).exclude(cancer_stage='').values_list('cancer_stage').annotate(count=Count('id'))
    )
    
    # Histology distribution
    histology_dist = dict(
        Condition.objects.filter(
            is_lung_cancer=True,
            histology_type__isnull=False
        ).exclude(histology_type='').values_list('histology_type').annotate(count=Count('id'))
    )
    
    # Total lung cancer conditions
    total = Condition.objects.filter(is_lung_cancer=True).count()
    
    # Active vs resolved
    status_dist = dict(
        Condition.objects.filter(is_lung_cancer=True).values_list('clinical_status').annotate(count=Count('id'))
    )
    
    return {
        'total_lung_cancer_diagnoses': total,
        'stage_distribution': stage_dist,
        'histology_distribution': histology_dist,
        'clinical_status_distribution': status_dist,
    }


@mcp.tool()
def get_ldct_screening_results() -> Dict[str, Any]:
    """
    Get summary of LDCT screening results in the database.
    
    Returns:
        Distribution of Lung-RADS categories and suspicious findings
    """
    ldct_obs = Observation.objects.filter(is_ldct_result=True)
    
    total = ldct_obs.count()
    
    # Lung-RADS distribution
    lungrads_dist = dict(
        ldct_obs.filter(lung_rads_category__isnull=False)
        .exclude(lung_rads_category='')
        .values_list('lung_rads_category')
        .annotate(count=Count('id'))
    )
    
    # Suspicious findings (4A, 4B, 4X)
    suspicious = ldct_obs.filter(lung_rads_category__in=['4A', '4B', '4X']).count()
    
    # Average nodule size for suspicious findings
    avg_nodule = ldct_obs.filter(
        lung_rads_category__in=['4A', '4B', '4X'],
        nodule_size_mm__isnull=False
    ).aggregate(avg=Avg('nodule_size_mm'))['avg']
    
    return {
        'total_ldct_screenings': total,
        'lung_rads_distribution': lungrads_dist,
        'suspicious_findings': suspicious,
        'suspicious_rate': round(suspicious / total * 100, 2) if total > 0 else 0,
        'average_suspicious_nodule_size_mm': round(float(avg_nodule), 1) if avg_nodule else None,
    }


@mcp.tool()
def find_similar_patients(patient_id: str, limit: int = 10) -> Dict[str, Any]:
    """
    Find patients similar to a given patient based on clinical characteristics.
    
    Args:
        patient_id: The UUID of the reference patient
        limit: Maximum number of similar patients to return
    
    Returns:
        List of similar patients with similarity scores
    """
    try:
        reference = Patient.objects.get(id=patient_id)
    except Patient.DoesNotExist:
        return {'error': f'Patient {patient_id} not found'}
    
    # Build query for similar patients
    queryset = Patient.objects.exclude(id=patient_id)
    
    # Match smoking status
    if reference.smoking_status != 'unknown':
        queryset = queryset.filter(smoking_status=reference.smoking_status)
    
    # Match similar age (within 10 years)
    if reference.birth_date:
        min_birth = reference.birth_date - timedelta(days=10*365)
        max_birth = reference.birth_date + timedelta(days=10*365)
        queryset = queryset.filter(birth_date__gte=min_birth, birth_date__lte=max_birth)
    
    # Match gender
    if reference.gender != 'unknown':
        queryset = queryset.filter(gender=reference.gender)
    
    # Match lung cancer status
    ref_has_lc = reference.conditions.filter(is_lung_cancer=True).exists()
    if ref_has_lc:
        queryset = queryset.filter(conditions__is_lung_cancer=True).distinct()
    
    # Order by similar pack-years
    if reference.pack_years:
        queryset = queryset.annotate(
            pack_diff=Avg('pack_years') - float(reference.pack_years)
        ).order_by('pack_diff')
    
    results = []
    for patient in queryset[:limit]:
        similarity = 0
        reasons = []
        
        if patient.smoking_status == reference.smoking_status:
            similarity += 25
            reasons.append('same smoking status')
        
        if patient.gender == reference.gender:
            similarity += 15
            reasons.append('same gender')
        
        if reference.pack_years and patient.pack_years:
            diff = abs(float(patient.pack_years) - float(reference.pack_years))
            if diff < 5:
                similarity += 30
                reasons.append('similar pack-years')
            elif diff < 10:
                similarity += 15
                reasons.append('somewhat similar pack-years')
        
        if patient.age and reference.age:
            age_diff = abs(patient.age - reference.age)
            if age_diff < 5:
                similarity += 20
                reasons.append('similar age')
            elif age_diff < 10:
                similarity += 10
                reasons.append('somewhat similar age')
        
        patient_has_lc = patient.conditions.filter(is_lung_cancer=True).exists()
        if patient_has_lc == ref_has_lc:
            similarity += 10
            reasons.append('same lung cancer status')
        
        results.append({
            'id': str(patient.id),
            'name': patient.full_name,
            'age': patient.age,
            'gender': patient.gender,
            'smoking_status': patient.smoking_status,
            'pack_years': float(patient.pack_years) if patient.pack_years else None,
            'similarity_score': similarity,
            'similarity_reasons': reasons,
        })
    
    # Sort by similarity score
    results.sort(key=lambda x: x['similarity_score'], reverse=True)
    
    return {
        'reference_patient': {
            'id': str(reference.id),
            'name': reference.full_name,
            'age': reference.age,
            'smoking_status': reference.smoking_status,
            'pack_years': float(reference.pack_years) if reference.pack_years else None,
        },
        'similar_patients': results,
    }


if __name__ == '__main__':
    mcp.run()