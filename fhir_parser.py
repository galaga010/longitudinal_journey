"""
FHIR resource parser for Synthea data.

REQ-TRACE: REQ-001 - Gather publicly available EHR data
"""

import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class FHIRParser:
    """
    Parser for FHIR R4 resources from Synthea.
    
    Handles Bundle resources containing Patient, Condition, Observation, etc.
    """
    
    # SNOMED codes indicating lung cancer
    LUNG_CANCER_CODES = {
        '254637007',  # Non-small cell lung cancer
        '254632001',  # Small cell carcinoma of lung
        '254633006',  # Adenocarcinoma of lung
        '254635004',  # Squamous cell carcinoma of lung
        '423121009',  # NSCLC stage I
        '423022009',  # NSCLC stage II
        '422968005',  # NSCLC stage III
        '423302008',  # NSCLC stage IV
        '93880001',   # Primary malignant neoplasm of lung
        '162573006',  # Suspected lung cancer
        '363358000',  # Malignant tumor of lung
    }
    
    # LOINC codes for smoking status
    SMOKING_LOINC = '72166-2'
    
    # LOINC codes for LDCT
    LDCT_CODES = {'24357-6', '30746-2', '87278-7', '24725-4'}
    
    def parse_bundle(self, bundle: Dict) -> Dict[str, List[Dict]]:
        """
        Parse a FHIR Bundle and extract resources by type.
        
        Args:
            bundle: FHIR Bundle dict
            
        Returns:
            Dict mapping resource types to lists of parsed resources
        """
        if bundle.get('resourceType') != 'Bundle':
            raise ValueError("Expected FHIR Bundle resource")
        
        resources = {
            'patients': [],
            'conditions': [],
            'observations': [],
            'procedures': [],
        }
        
        entries = bundle.get('entry', [])
        
        for entry in entries:
            resource = entry.get('resource', {})
            resource_type = resource.get('resourceType')
            
            if resource_type == 'Patient':
                parsed = self.parse_patient(resource)
                if parsed:
                    resources['patients'].append(parsed)
            
            elif resource_type == 'Condition':
                parsed = self.parse_condition(resource)
                if parsed:
                    resources['conditions'].append(parsed)
            
            elif resource_type == 'Observation':
                parsed = self.parse_observation(resource)
                if parsed:
                    resources['observations'].append(parsed)
            
            elif resource_type == 'Procedure':
                parsed = self.parse_procedure(resource)
                if parsed:
                    resources['procedures'].append(parsed)
        
        return resources
    
    def parse_patient(self, resource: Dict) -> Optional[Dict]:
        """Parse FHIR Patient resource."""
        try:
            fhir_id = resource.get('id', '')
            
            # Parse name
            name_given = ''
            name_family = ''
            names = resource.get('name', [])
            if names:
                name = names[0]
                given = name.get('given', [])
                name_given = given[0] if given else ''
                name_family = name.get('family', '')
            
            # Parse address
            address = {}
            addresses = resource.get('address', [])
            if addresses:
                addr = addresses[0]
                address = {
                    'city': addr.get('city', ''),
                    'state': addr.get('state', ''),
                    'postal_code': addr.get('postalCode', ''),
                }
            
            # Parse deceased
            deceased_boolean = resource.get('deceasedBoolean', False)
            deceased_datetime = resource.get('deceasedDateTime')
            if deceased_datetime:
                deceased_datetime = self._parse_datetime(deceased_datetime)
                deceased_boolean = True
            
            # Parse identifier (MRN)
            identifier_mrn = None
            identifiers = resource.get('identifier', [])
            for ident in identifiers:
                if ident.get('type', {}).get('coding', [{}])[0].get('code') == 'MR':
                    identifier_mrn = ident.get('value')
                    break
            
            return {
                'fhir_id': fhir_id,
                'identifier_mrn': identifier_mrn,
                'name_given': name_given,
                'name_family': name_family,
                'birth_date': resource.get('birthDate'),
                'gender': resource.get('gender', 'unknown'),
                'deceased_boolean': deceased_boolean,
                'deceased_datetime': deceased_datetime,
                'address_city': address.get('city', ''),
                'address_state': address.get('state', ''),
                'address_postal_code': address.get('postal_code', ''),
                'marital_status': self._get_codeable_concept_display(resource.get('maritalStatus')),
            }
        except Exception as e:
            logger.error(f"Error parsing Patient: {e}")
            return None
    
    def parse_condition(self, resource: Dict) -> Optional[Dict]:
        """Parse FHIR Condition resource."""
        try:
            fhir_id = resource.get('id', '')
            
            # Get patient reference
            subject = resource.get('subject', {})
            patient_ref = subject.get('reference', '').replace('urn:uuid:', '')
            
            # Parse code
            code = resource.get('code', {})
            coding = code.get('coding', [{}])[0]
            code_system = coding.get('system', '')
            code_value = coding.get('code', '')
            code_display = coding.get('display', '')
            
            # Check if lung cancer
            is_lung_cancer = code_value in self.LUNG_CANCER_CODES
            
            # Parse clinical status
            clinical_status_coding = resource.get('clinicalStatus', {}).get('coding', [{}])[0]
            clinical_status = clinical_status_coding.get('code', 'active')
            
            # Parse verification status
            verification_status_coding = resource.get('verificationStatus', {}).get('coding', [{}])[0]
            verification_status = verification_status_coding.get('code', 'confirmed')
            
            # Parse dates
            onset_datetime = resource.get('onsetDateTime')
            if onset_datetime:
                onset_datetime = self._parse_datetime(onset_datetime)
            
            abatement_datetime = resource.get('abatementDateTime')
            if abatement_datetime:
                abatement_datetime = self._parse_datetime(abatement_datetime)
            
            recorded_date = resource.get('recordedDate')
            
            return {
                'fhir_id': fhir_id,
                'patient_fhir_id': patient_ref,
                'code_system': code_system,
                'code_value': code_value,
                'code_display': code_display,
                'clinical_status': clinical_status,
                'verification_status': verification_status,
                'onset_datetime': onset_datetime,
                'abatement_datetime': abatement_datetime,
                'recorded_date': recorded_date,
                'is_lung_cancer': is_lung_cancer,
            }
        except Exception as e:
            logger.error(f"Error parsing Condition: {e}")
            return None
    
    def parse_observation(self, resource: Dict) -> Optional[Dict]:
        """Parse FHIR Observation resource."""
        try:
            fhir_id = resource.get('id', '')
            
            # Get patient reference
            subject = resource.get('subject', {})
            patient_ref = subject.get('reference', '').replace('urn:uuid:', '')
            
            # Parse code
            code = resource.get('code', {})
            coding = code.get('coding', [{}])[0]
            code_system = coding.get('system', '')
            code_value = coding.get('code', '')
            code_display = coding.get('display', '')
            
            # Parse value
            value_quantity = None
            value_unit = ''
            value_string = ''
            
            if 'valueQuantity' in resource:
                vq = resource['valueQuantity']
                value_quantity = vq.get('value')
                value_unit = vq.get('unit', '')
            elif 'valueString' in resource:
                value_string = resource['valueString']
            elif 'valueCodeableConcept' in resource:
                value_string = self._get_codeable_concept_display(resource['valueCodeableConcept'])
            
            # Parse dates
            effective_datetime = resource.get('effectiveDateTime')
            if effective_datetime:
                effective_datetime = self._parse_datetime(effective_datetime)
            
            # Check if LDCT result
            is_ldct = code_value in self.LDCT_CODES
            
            # Check if smoking status observation
            smoking_status = None
            if code_value == self.SMOKING_LOINC:
                smoking_status = value_string.lower() if value_string else None
            
            return {
                'fhir_id': fhir_id,
                'patient_fhir_id': patient_ref,
                'code_system': code_system,
                'code_value': code_value,
                'code_display': code_display,
                'status': resource.get('status', 'final'),
                'value_quantity': value_quantity,
                'value_unit': value_unit,
                'value_string': value_string,
                'effective_datetime': effective_datetime,
                'is_ldct_result': is_ldct,
                'smoking_status': smoking_status,
            }
        except Exception as e:
            logger.error(f"Error parsing Observation: {e}")
            return None
    
    def parse_procedure(self, resource: Dict) -> Optional[Dict]:
        """Parse FHIR Procedure resource."""
        try:
            fhir_id = resource.get('id', '')
            
            # Get patient reference
            subject = resource.get('subject', {})
            patient_ref = subject.get('reference', '').replace('urn:uuid:', '')
            
            # Parse code
            code = resource.get('code', {})
            coding = code.get('coding', [{}])[0]
            code_system = coding.get('system', '')
            code_value = coding.get('code', '')
            code_display = coding.get('display', '')
            
            # Parse performed date
            performed_datetime = resource.get('performedDateTime') or resource.get('performedPeriod', {}).get('start')
            if performed_datetime:
                performed_datetime = self._parse_datetime(performed_datetime)
            
            return {
                'fhir_id': fhir_id,
                'patient_fhir_id': patient_ref,
                'code_system': code_system,
                'code_value': code_value,
                'code_display': code_display,
                'status': resource.get('status', 'completed'),
                'performed_datetime': performed_datetime,
            }
        except Exception as e:
            logger.error(f"Error parsing Procedure: {e}")
            return None
    
    def _parse_datetime(self, dt_string: str) -> Optional[datetime]:
        """Parse FHIR datetime string."""
        if not dt_string:
            return None
        
        # Try various formats
        formats = [
            '%Y-%m-%dT%H:%M:%S%z',
            '%Y-%m-%dT%H:%M:%S.%f%z',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%d',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(dt_string[:26].replace('Z', '+00:00'), fmt)
            except ValueError:
                continue
        
        # Last resort - just get the date
        try:
            return datetime.strptime(dt_string[:10], '%Y-%m-%d')
        except ValueError:
            logger.warning(f"Could not parse datetime: {dt_string}")
            return None
    
    def _get_codeable_concept_display(self, cc: Optional[Dict]) -> str:
        """Extract display text from CodeableConcept."""
        if not cc:
            return ''
        
        # Try text first
        if cc.get('text'):
            return cc['text']
        
        # Fall back to coding display
        coding = cc.get('coding', [])
        if coding:
            return coding[0].get('display', '')
        
        return ''