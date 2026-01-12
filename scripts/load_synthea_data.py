#!/usr/bin/env python
"""
Load Synthea FHIR data into the lung cancer EHR platform.

This script parses FHIR bundles and loads patient data into Django models.
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime, date
from decimal import Decimal
import logging

# Add parent directory to path for Django imports
sys.path.append(str(Path(__file__).parent.parent))

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
import django
django.setup()

from django.db import transaction
from django.utils import timezone

# Import models
from apps.patients.models import Patient, PatientNote
from apps.conditions.models import Condition
from apps.observations.models import Observation
from apps.procedures.models import Procedure

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SyntheaDataLoader:
    """Load Synthea FHIR data into the platform."""
    
    def __init__(self, data_dir='data/synthea/fhir_bundles'):
        """Initialize the data loader."""
        self.data_dir = Path(data_dir)
        self.stats = {
            'patients_loaded': 0,
            'conditions_loaded': 0,
            'observations_loaded': 0,
            'procedures_loaded': 0,
            'errors': []
        }
    
    def load_all_bundles(self):
        """Load all FHIR bundles from the data directory."""
        if not self.data_dir.exists():
            logger.error(f"Data directory not found: {self.data_dir}")
            return
        
        json_files = list(self.data_dir.glob('*.json'))
        logger.info(f"Found {len(json_files)} FHIR bundle files")
        
        for json_file in json_files:
            logger.info(f"Processing: {json_file.name}")
            try:
                self.load_bundle(json_file)
            except Exception as e:
                logger.error(f"Error processing {json_file.name}: {e}")
                self.stats['errors'].append(f"{json_file.name}: {str(e)}")
        
        self.print_summary()
    
    def load_bundle(self, json_file):
        """Load a single FHIR bundle."""
        with open(json_file, 'r') as f:
            bundle = json.load(f)
        
        if bundle.get('resourceType') != 'Bundle':
            logger.warning(f"Not a bundle: {json_file.name}")
            return
        
        # Process entries in order: Patients first, then other resources
        entries = bundle.get('entry', [])
        
        # First pass: Load patients
        patient_map = {}
        for entry in entries:
            resource = entry.get('resource', {})
            if resource.get('resourceType') == 'Patient':
                patient = self.load_patient(resource)
                if patient:
                    patient_map[f"Patient/{resource['id']}"] = patient
        
        # Second pass: Load other resources
        for entry in entries:
            resource = entry.get('resource', {})
            resource_type = resource.get('resourceType')
            
            if resource_type == 'Condition':
                self.load_condition(resource, patient_map)
            elif resource_type == 'Observation':
                self.load_observation(resource, patient_map)
            elif resource_type == 'Procedure':
                self.load_procedure(resource, patient_map)
    
    @transaction.atomic
    def load_patient(self, resource):
        """Load a Patient resource."""
        try:
            fhir_id = resource.get('id', '')
            
            # Check if patient already exists
            patient, created = Patient.objects.get_or_create(
                fhir_id=fhir_id,
                defaults=self.parse_patient(resource)
            )
            
            if created:
                self.stats['patients_loaded'] += 1
                logger.debug(f"Created patient: {patient.get_full_name()}")
            
            return patient
        
        except Exception as e:
            logger.error(f"Error loading patient: {e}")
            return None
    
    def parse_patient(self, resource):
        """Parse FHIR Patient resource into model fields."""
        data = {
            'source_dataset': 'synthea'
        }
        
        # Name
        name = resource.get('name', [{}])[0]
        data['name_family'] = name.get('family', '')
        given_names = name.get('given', [])
        data['name_given'] = given_names[0] if given_names else ''
        data['name_middle'] = given_names[1] if len(given_names) > 1 else ''
        
        # Demographics
        data['gender'] = resource.get('gender', 'unknown')
        
        birth_date = resource.get('birthDate')
        if birth_date:
            data['birth_date'] = datetime.strptime(birth_date, '%Y-%m-%d').date()
        
        # Deceased status
        deceased = resource.get('deceasedBoolean', False)
        data['deceased_boolean'] = deceased
        deceased_datetime = resource.get('deceasedDateTime')
        if deceased_datetime:
            data['deceased_datetime'] = datetime.fromisoformat(deceased_datetime.replace('Z', '+00:00'))
        
        # Address
        address = resource.get('address', [{}])[0]
        data['address_line1'] = ' '.join(address.get('line', []))
        data['address_city'] = address.get('city', '')
        data['address_state'] = address.get('state', '')
        data['address_postal_code'] = address.get('postalCode', '')
        data['address_country'] = address.get('country', 'USA')
        
        # Identifiers
        for identifier in resource.get('identifier', []):
            system = identifier.get('system', '')
            value = identifier.get('value', '')
            if 'ssn' in system.lower():
                data['identifier_ssn_last4'] = value[-4:] if len(value) >= 4 else value
            elif 'medical' in system.lower():
                data['identifier_mrn'] = value
        
        # Extensions (Synthea-specific)
        for ext in resource.get('extension', []):
            url = ext.get('url', '')
            
            # Smoking status
            if 'smoking' in url.lower():
                smoking_code = ext.get('valueCodeableConcept', {}).get('coding', [{}])[0]
                display = smoking_code.get('display', '').lower()
                if 'never' in display:
                    data['smoking_status'] = 'never'
                elif 'former' in display or 'ex' in display:
                    data['smoking_status'] = 'former'
                elif 'current' in display:
                    data['smoking_status'] = 'current'
        
        # Race and ethnicity
        for ext in resource.get('extension', []):
            if 'race' in ext.get('url', '').lower():
                data['race'] = ext.get('valueString', '')
            elif 'ethnicity' in ext.get('url', '').lower():
                data['ethnicity'] = ext.get('valueString', '')
        
        return data
    
    @transaction.atomic
    def load_condition(self, resource, patient_map):
        """Load a Condition resource."""
        try:
            # Get patient reference
            subject_ref = resource.get('subject', {}).get('reference', '')
            patient = patient_map.get(subject_ref)
            
            if not patient:
                logger.warning(f"Patient not found for condition: {subject_ref}")
                return None
            
            fhir_id = resource.get('id', '')
            
            # Parse condition
            code = resource.get('code', {}).get('coding', [{}])[0]
            
            condition_data = {
                'patient': patient,
                'code_system': code.get('system', '').split('/')[-1].upper(),
                'code_value': code.get('code', ''),
                'code_display': code.get('display', ''),
                'source_dataset': 'synthea'
            }
            
            # Clinical status
            clinical_status = resource.get('clinicalStatus', {}).get('coding', [{}])[0]
            condition_data['clinical_status'] = clinical_status.get('code', 'active')
            
            # Verification status
            verification = resource.get('verificationStatus', {}).get('coding', [{}])[0]
            condition_data['verification_status'] = verification.get('code', 'confirmed')
            
            # Dates
            onset = resource.get('onsetDateTime')
            if onset:
                condition_data['onset_datetime'] = datetime.fromisoformat(onset.replace('Z', '+00:00'))
            
            recorded = resource.get('recordedDate')
            if recorded:
                condition_data['recorded_date'] = datetime.strptime(recorded, '%Y-%m-%d').date()
            else:
                condition_data['recorded_date'] = timezone.now().date()
            
            # Check for lung cancer
            if 'ICD' in condition_data['code_system']:
                if condition_data['code_value'].startswith('C34') or \
                   condition_data['code_value'].startswith('C78.0'):
                    condition_data['is_lung_cancer'] = True
                    
                    # Extract stage if available
                    for ext in resource.get('extension', []):
                        if 'stage' in ext.get('url', '').lower():
                            stage_code = ext.get('valueCodeableConcept', {}).get('coding', [{}])[0]
                            condition_data['cancer_stage'] = stage_code.get('code', '')
            
            # Create or get condition
            condition, created = Condition.objects.get_or_create(
                fhir_id=fhir_id,
                defaults=condition_data
            )
            
            if created:
                self.stats['conditions_loaded'] += 1
                logger.debug(f"Created condition: {condition.code_display}")
            
            return condition
        
        except Exception as e:
            logger.error(f"Error loading condition: {e}")
            return None
    
    @transaction.atomic
    def load_observation(self, resource, patient_map):
        """Load an Observation resource."""
        try:
            # Get patient reference
            subject_ref = resource.get('subject', {}).get('reference', '')
            patient = patient_map.get(subject_ref)
            
            if not patient:
                logger.warning(f"Patient not found for observation: {subject_ref}")
                return None
            
            fhir_id = resource.get('id', '')
            
            # Parse observation
            code = resource.get('code', {}).get('coding', [{}])[0]
            
            obs_data = {
                'patient': patient,
                'status': resource.get('status', 'final'),
                'code_system': code.get('system', '').split('/')[-1].upper(),
                'code_value': code.get('code', ''),
                'code_display': code.get('display', ''),
                'source_dataset': 'synthea'
            }
            
            # Category
            category = resource.get('category', [{}])[0].get('coding', [{}])[0]
            category_code = category.get('code', '')
            if category_code:
                obs_data['category'] = category_code
            
            # Value
            if 'valueQuantity' in resource:
                value = resource['valueQuantity']
                obs_data['value_quantity'] = Decimal(str(value.get('value', 0)))
                obs_data['value_unit'] = value.get('unit', '')
            elif 'valueCodeableConcept' in resource:
                concept = resource['valueCodeableConcept'].get('coding', [{}])[0]
                obs_data['value_codeable_concept'] = concept.get('display', '')
            elif 'valueString' in resource:
                obs_data['value_string'] = resource['valueString']
            
            # Components (for composite observations like smoking)
            for component in resource.get('component', []):
                comp_code = component.get('code', {}).get('coding', [{}])[0]
                
                # Pack years
                if 'pack' in comp_code.get('display', '').lower():
                    if 'valueQuantity' in component:
                        pack_years = component['valueQuantity'].get('value')
                        if pack_years:
                            patient.pack_years = Decimal(str(pack_years))
                            patient.save(update_fields=['pack_years'])
            
            # Dates
            effective = resource.get('effectiveDateTime')
            if effective:
                obs_data['effective_datetime'] = datetime.fromisoformat(effective.replace('Z', '+00:00'))
            else:
                obs_data['effective_datetime'] = timezone.now()
            
            # Special handling for LDCT results
            if 'CT' in obs_data['code_display'].upper() and 'chest' in obs_data['code_display'].lower():
                obs_data['is_ldct_result'] = True
                
                # Look for Lung-RADS in interpretation
                interpretation = resource.get('interpretation', [{}])[0].get('coding', [{}])[0]
                if 'RADS' in interpretation.get('display', '').upper():
                    obs_data['lung_rads_category'] = interpretation.get('code', '')
            
            # Create or get observation
            observation, created = Observation.objects.get_or_create(
                fhir_id=fhir_id,
                defaults=obs_data
            )
            
            if created:
                self.stats['observations_loaded'] += 1
                logger.debug(f"Created observation: {observation.code_display}")
            
            return observation
        
        except Exception as e:
            logger.error(f"Error loading observation: {e}")
            return None
    
    @transaction.atomic
    def load_procedure(self, resource, patient_map):
        """Load a Procedure resource."""
        try:
            # Get patient reference
            subject_ref = resource.get('subject', {}).get('reference', '')
            patient = patient_map.get(subject_ref)
            
            if not patient:
                logger.warning(f"Patient not found for procedure: {subject_ref}")
                return None
            
            fhir_id = resource.get('id', '')
            
            # Parse procedure
            code = resource.get('code', {}).get('coding', [{}])[0]
            
            proc_data = {
                'patient': patient,
                'status': resource.get('status', 'completed'),
                'code_system': code.get('system', '').split('/')[-1].upper(),
                'code_value': code.get('code', ''),
                'code_display': code.get('display', ''),
                'source_dataset': 'synthea'
            }
            
            # Dates
            performed = resource.get('performedDateTime')
            if performed:
                proc_data['performed_datetime'] = datetime.fromisoformat(performed.replace('Z', '+00:00'))
            
            # Body site
            body_site = resource.get('bodySite', [{}])[0].get('coding', [{}])[0]
            if body_site:
                proc_data['body_site_code'] = body_site.get('code', '')
                proc_data['body_site_display'] = body_site.get('display', '')
            
            # Check if lung-related
            display_lower = proc_data['code_display'].lower()
            if any(term in display_lower for term in ['lung', 'bronch', 'thorac', 'chest', 'pulmon']):
                proc_data['is_lung_procedure'] = True
            
            # Create or get procedure
            procedure, created = Procedure.objects.get_or_create(
                fhir_id=fhir_id,
                defaults=proc_data
            )
            
            if created:
                self.stats['procedures_loaded'] += 1
                logger.debug(f"Created procedure: {procedure.code_display}")
            
            return procedure
        
        except Exception as e:
            logger.error(f"Error loading procedure: {e}")
            return None
    
    def print_summary(self):
        """Print loading summary."""
        print("\n" + "="*60)
        print("Data Loading Summary")
        print("="*60)
        print(f"✅ Patients loaded:     {self.stats['patients_loaded']}")
        print(f"✅ Conditions loaded:   {self.stats['conditions_loaded']}")
        print(f"✅ Observations loaded: {self.stats['observations_loaded']}")
        print(f"✅ Procedures loaded:   {self.stats['procedures_loaded']}")
        
        if self.stats['errors']:
            print(f"\n⚠️  Errors encountered: {len(self.stats['errors'])}")
            for error in self.stats['errors'][:5]:
                print(f"   - {error}")
        
        # Database statistics
        print("\n📊 Database Statistics:")
        print(f"   Total patients:        {Patient.objects.count()}")
        print(f"   With lung cancer:      {Patient.objects.filter(has_lung_cancer=True).count()}")
        print(f"   LDCT eligible:         {Patient.objects.filter(ldct_eligible=True).count()}")
        print(f"   Current smokers:       {Patient.objects.filter(smoking_status='current').count()}")
        print(f"   Former smokers:        {Patient.objects.filter(smoking_status='former').count()}")
        print("="*60)


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Load Synthea FHIR data')
    parser.add_argument(
        '--data-dir',
        default='data/synthea/fhir_bundles',
        help='Directory containing FHIR bundle files'
    )
    parser.add_argument(
        '--clear',
        action='store_true',
        help='Clear existing data before loading'
    )
    
    args = parser.parse_args()
    
    if args.clear:
        logger.warning("Clearing existing data...")
        Patient.objects.all().delete()
        logger.info("Existing data cleared")
    
    loader = SyntheaDataLoader(args.data_dir)
    loader.load_all_bundles()


if __name__ == '__main__':
    main()
