"""
Synthea data loader for ingesting FHIR bundles.

REQ-TRACE: REQ-001 - Gather publicly available EHR data
REQ-TRACE: REQ-002 - Store data in database
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional
from datetime import date
from decimal import Decimal

from django.db import transaction
from django.conf import settings

from apps.patients.models import Patient
from apps.conditions.models import Condition
from apps.observations.models import Observation, Procedure
from .fhir_parser import FHIRParser

logger = logging.getLogger(__name__)


class SyntheaLoader:
    """
    Loader for Synthea FHIR data.
    
    Processes FHIR Bundle JSON files and creates database records.
    """
    
    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = Path(data_dir or settings.SYNTHEA_DATA_DIR)
        self.parser = FHIRParser()
        self.stats = {
            'files_processed': 0,
            'patients_created': 0,
            'conditions_created': 0,
            'observations_created': 0,
            'procedures_created': 0,
            'errors': 0,
        }
    
    def load_all(self, limit: Optional[int] = None) -> Dict:
        """
        Load all FHIR bundles from data directory.
        
        Args:
            limit: Maximum number of files to process
            
        Returns:
            Statistics dict
        """
        fhir_dir = self.data_dir / 'fhir'
        
        if not fhir_dir.exists():
            # Try looking in output folder
            fhir_dir = self.data_dir / 'output' / 'fhir'
        
        if not fhir_dir.exists():
            logger.error(f"FHIR directory not found: {fhir_dir}")
            return self.stats
        
        # Find all JSON files
        json_files = list(fhir_dir.glob('*.json'))
        logger.info(f"Found {len(json_files)} FHIR bundle files")
        
        if limit:
            json_files = json_files[:limit]
        
        for file_path in json_files:
            try:
                self.load_bundle_file(file_path)
                self.stats['files_processed'] += 1
                
                if self.stats['files_processed'] % 100 == 0:
                    logger.info(f"Processed {self.stats['files_processed']} files...")
                    
            except Exception as e:
                logger.error(f"Error loading {file_path}: {e}")
                self.stats['errors'] += 1
        
        logger.info(f"Loading complete. Stats: {self.stats}")
        return self.stats
    
    def load_bundle_file(self, file_path: Path) -> None:
        """Load a single FHIR bundle file."""
        with open(file_path, 'r') as f:
            bundle = json.load(f)
        
        self.load_bundle(bundle, source_dataset='synthea')
    
    @transaction.atomic
    def load_bundle(self, bundle: Dict, source_dataset: str = 'synthea') -> None:
        """
        Load a FHIR bundle into the database.
        
        Uses atomic transaction to ensure data consistency.
        """
        # Parse the bundle
        resources = self.parser.parse_bundle(bundle)
        
        # Create patients first (needed for foreign keys)
        patient_map = {}  # fhir_id -> Patient instance
        
        for patient_data in resources['patients']:
            patient = self._create_patient(patient_data, source_dataset)
            if patient:
                patient_map[patient_data['fhir_id']] = patient
                self.stats['patients_created'] += 1
        
        # Process smoking observations to update patient records
        for obs_data in resources['observations']:
            if obs_data.get('smoking_status'):
                patient_fhir_id = obs_data['patient_fhir_id']
                if patient_fhir_id in patient_map:
                    self._update_patient_smoking(patient_map[patient_fhir_id], obs_data)
        
        # Create conditions
        for condition_data in resources['conditions']:
            patient_fhir_id = condition_data.pop('patient_fhir_id')
            patient = patient_map.get(patient_fhir_id)
            
            if patient:
                self._create_condition(condition_data, patient)
                self.stats['conditions_created'] += 1
        
        # Create observations
        for obs_data in resources['observations']:
            patient_fhir_id = obs_data.pop('patient_fhir_id')
            patient = patient_map.get(patient_fhir_id)
            
            if patient:
                obs_data.pop('smoking_status', None)  # Remove, already processed
                self._create_observation(obs_data, patient)
                self.stats['observations_created'] += 1
        
        # Create procedures
        for proc_data in resources['procedures']:
            patient_fhir_id = proc_data.pop('patient_fhir_id')
            patient = patient_map.get(patient_fhir_id)
            
            if patient:
                self._create_procedure(proc_data, patient)
                self.stats['procedures_created'] += 1
    
    def _create_patient(self, data: Dict, source_dataset: str) -> Optional[Patient]:
        """Create or update a Patient record."""
        try:
            patient, created = Patient.objects.update_or_create(
                fhir_id=data['fhir_id'],
                defaults={
                    'identifier_mrn': data.get('identifier_mrn'),
                    'name_given': data.get('name_given', ''),
                    'name_family': data.get('name_family', ''),
                    'birth_date': data.get('birth_date'),
                    'gender': data.get('gender', 'unknown'),
                    'deceased_boolean': data.get('deceased_boolean', False),
                    'deceased_datetime': data.get('deceased_datetime'),
                    'address_city': data.get('address_city', ''),
                    'address_state': data.get('address_state', ''),
                    'address_postal_code': data.get('address_postal_code', ''),
                    'marital_status': data.get('marital_status', ''),
                    'source_dataset': source_dataset,
                }
            )
            return patient
        except Exception as e:
            logger.error(f"Error creating patient {data.get('fhir_id')}: {e}")
            return None
    
    def _update_patient_smoking(self, patient: Patient, obs_data: Dict) -> None:
        """Update patient smoking status from observation."""
        smoking_status = obs_data.get('smoking_status', '').lower()
        
        # Map Synthea smoking status values
        status_map = {
            'current': 'current',
            'former': 'former',
            'never': 'never',
            'ex-smoker': 'former',
            'current-every-day': 'current',
            'current-some-day': 'current',
        }
        
        mapped_status = status_map.get(smoking_status)
        if mapped_status:
            patient.smoking_status = mapped_status
            
            # Calculate approximate pack-years for smokers
            if mapped_status in ['current', 'former'] and patient.birth_date:
                # Rough estimate: assume started at 18, average 1 pack/day
                age = (date.today() - patient.birth_date).days // 365
                years_smoked = max(0, age - 18)
                if mapped_status == 'former':
                    years_smoked = years_smoked * 0.7  # Estimate quit earlier
                patient.pack_years = Decimal(str(years_smoked))
            
            patient.save(update_fields=['smoking_status', 'pack_years'])
    
    def _create_condition(self, data: Dict, patient: Patient) -> Optional[Condition]:
        """Create a Condition record."""
        try:
            condition, created = Condition.objects.update_or_create(
                fhir_id=data['fhir_id'],
                defaults={
                    'patient': patient,
                    'code_system': data.get('code_system', ''),
                    'code_value': data.get('code_value', ''),
                    'code_display': data.get('code_display', ''),
                    'clinical_status': data.get('clinical_status', 'active'),
                    'verification_status': data.get('verification_status', 'confirmed'),
                    'onset_datetime': data.get('onset_datetime'),
                    'abatement_datetime': data.get('abatement_datetime'),
                    'recorded_date': data.get('recorded_date'),
                    'is_lung_cancer': data.get('is_lung_cancer', False),
                }
            )
            return condition
        except Exception as e:
            logger.error(f"Error creating condition {data.get('fhir_id')}: {e}")
            return None
    
    def _create_observation(self, data: Dict, patient: Patient) -> Optional[Observation]:
        """Create an Observation record."""
        try:
            observation, created = Observation.objects.update_or_create(
                fhir_id=data['fhir_id'],
                defaults={
                    'patient': patient,
                    'code_system': data.get('code_system', ''),
                    'code_value': data.get('code_value', ''),
                    'code_display': data.get('code_display', ''),
                    'status': data.get('status', 'final'),
                    'value_quantity': data.get('value_quantity'),
                    'value_unit': data.get('value_unit', ''),
                    'value_string': data.get('value_string', ''),
                    'effective_datetime': data.get('effective_datetime'),
                    'is_ldct_result': data.get('is_ldct_result', False),
                }
            )
            return observation
        except Exception as e:
            logger.error(f"Error creating observation {data.get('fhir_id')}: {e}")
            return None
    
    def _create_procedure(self, data: Dict, patient: Patient) -> Optional[Procedure]:
        """Create a Procedure record."""
        try:
            procedure, created = Procedure.objects.update_or_create(
                fhir_id=data['fhir_id'],
                defaults={
                    'patient': patient,
                    'code_system': data.get('code_system', ''),
                    'code_value': data.get('code_value', ''),
                    'code_display': data.get('code_display', ''),
                    'status': data.get('status', 'completed'),
                    'performed_datetime': data.get('performed_datetime'),
                }
            )
            return procedure
        except Exception as e:
            logger.error(f"Error creating procedure {data.get('fhir_id')}: {e}")
            return None