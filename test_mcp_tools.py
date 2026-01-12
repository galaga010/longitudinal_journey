#!/usr/bin/env python
"""
Test the MCP server tools directly without Claude Desktop.

This script demonstrates how to use the MCP tools programmatically.
"""

import os
import sys
import json
from pathlib import Path

# Add parent directory to path for Django imports
sys.path.append(str(Path(__file__).parent.parent))

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
import django
django.setup()

# Import the MCP tools
from mcp_server.server import (
    search_patients,
    build_cohort,
    get_statistics,
    retrieve_documents,
    generate_patient_timeline
)
from mcp_server.server import (
    PatientSearchParams,
    CohortBuilderParams,
    StatisticsParams,
    DocumentRetrievalParams,
    TimelineParams
)


def test_search_patients():
    """Test searching for patients."""
    print("\n" + "="*60)
    print("TESTING: Search for patients with lung cancer")
    print("="*60)
    
    params = PatientSearchParams(
        has_lung_cancer=True,
        limit=10
    )
    result = search_patients(params)
    
    if result['success']:
        print(f"✅ Found {result['count']} patients with lung cancer")
        for patient in result['patients']:
            print(f"  - {patient['name']}: Stage {patient['cancer_stage'] or 'Unknown'}")
    else:
        print(f"❌ Error: {result['error']}")


def test_ldct_eligible():
    """Test finding LDCT-eligible patients."""
    print("\n" + "="*60)
    print("TESTING: Find LDCT-eligible patients")
    print("="*60)
    
    params = PatientSearchParams(
        ldct_eligible=True,
        limit=10
    )
    result = search_patients(params)
    
    if result['success']:
        print(f"✅ Found {result['count']} LDCT-eligible patients")
        for patient in result['patients']:
            print(f"  - {patient['name']}: {patient['pack_years']} pack-years, {patient['smoking_status']}")
    else:
        print(f"❌ Error: {result['error']}")


def test_build_cohort():
    """Test building a research cohort."""
    print("\n" + "="*60)
    print("TESTING: Build cohort of high-risk smokers")
    print("="*60)
    
    params = CohortBuilderParams(
        name="High-Risk Smokers for LDCT Screening",
        description="Patients meeting USPSTF criteria for lung cancer screening",
        smoking_history_required=True,
        min_ldct_scans=0,
        save_cohort=False
    )
    result = build_cohort(params)
    
    if result['success']:
        print(f"✅ Built cohort with {result['patient_count']} patients")
        print(f"Statistics:")
        stats = result['statistics']
        print(f"  - Smoking distribution: {stats.get('smoking_distribution', {})}")
        print(f"  - Cancer patients: {stats.get('cancer_patients', 0)}")
        print(f"  - LDCT eligible: {stats.get('ldct_eligible', 0)}")
    else:
        print(f"❌ Error: {result['error']}")


def test_statistics():
    """Test getting population statistics."""
    print("\n" + "="*60)
    print("TESTING: Get population statistics")
    print("="*60)
    
    params = StatisticsParams(
        metrics=["demographics", "smoking", "cancer", "screening"]
    )
    result = get_statistics(params)
    
    if result['success']:
        print(f"✅ Statistics for {result['statistics']['patient_count']} patients:")
        
        metrics = result['statistics']['metrics']
        
        if 'demographics' in metrics:
            demo = metrics['demographics']
            print(f"\nDemographics:")
            print(f"  - Average age: {demo.get('avg_age', 'N/A')}")
            print(f"  - Gender distribution: {demo.get('gender_distribution', {})}")
        
        if 'smoking' in metrics:
            smoking = metrics['smoking']
            print(f"\nSmoking:")
            print(f"  - Current smokers: {smoking.get('current_smokers', 0)}")
            print(f"  - Former smokers: {smoking.get('former_smokers', 0)}")
            print(f"  - Average pack-years: {smoking.get('avg_pack_years', 'N/A')}")
        
        if 'cancer' in metrics:
            cancer = metrics['cancer']
            print(f"\nCancer:")
            print(f"  - Total cancer patients: {cancer.get('total_cancer_patients', 0)}")
            print(f"  - Stage distribution: {cancer.get('stage_distribution', {})}")
        
        if 'screening' in metrics:
            screening = metrics['screening']
            print(f"\nScreening:")
            print(f"  - LDCT eligible: {screening.get('ldct_eligible', 0)}")
            print(f"  - LDCT completed: {screening.get('ldct_completed', 0)}")
    else:
        print(f"❌ Error: {result['error']}")


def test_patient_timeline():
    """Test generating a patient timeline."""
    print("\n" + "="*60)
    print("TESTING: Generate patient timeline")
    print("="*60)
    
    # First, get a patient ID
    from apps.patients.models import Patient
    patient = Patient.objects.first()
    
    if not patient:
        print("❌ No patients in database. Load some data first!")
        return
    
    print(f"Generating timeline for: {patient.get_full_name()}")
    
    params = TimelineParams(
        patient_id=str(patient.id),
        include_conditions=True,
        include_procedures=True,
        include_observations=True,
        include_notes=False
    )
    result = generate_patient_timeline(params)
    
    if result['success']:
        print(f"✅ Generated timeline with {result['event_count']} events")
        
        # Show first 5 events
        timeline = result['timeline'][:5]
        for event in timeline:
            print(f"\n  📅 {event['date'] or 'Unknown date'}")
            print(f"     Type: {event['type']}")
            print(f"     Event: {event['event']}")
            print(f"     Details: {event['details']}")
    else:
        print(f"❌ Error: {result['error']}")


def main():
    """Run all tests."""
    print("""
    ╔════════════════════════════════════════════════╗
    ║   MCP Tools Test Suite                        ║
    ║   Testing Lung Cancer EHR Platform Tools      ║
    ╚════════════════════════════════════════════════╝
    """)
    
    # Run tests
    test_search_patients()
    test_ldct_eligible()
    test_build_cohort()
    test_statistics()
    test_patient_timeline()
    
    print("\n" + "="*60)
    print("Testing complete!")
    print("="*60)


if __name__ == "__main__":
    main()
