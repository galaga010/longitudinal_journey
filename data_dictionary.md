# Data Dictionary - Lung Cancer EHR Platform

## Overview

This data dictionary documents all data elements collected and stored in the Lung Cancer Clinical Data Intelligence Platform. Data elements are aligned with HL7 FHIR R4 standards where applicable.

---

## 1. Patient Data Elements

### 1.1 Demographics (patients table)

| Field Name | Data Type | FHIR Mapping | Description | Source | Example |
|------------|-----------|--------------|-------------|--------|---------|
| id | UUID | - | Internal unique identifier | System | `a1b2c3d4-...` |
| fhir_id | VARCHAR(64) | Patient.id | FHIR resource identifier | Synthea | `urn:uuid:...` |
| identifier_mrn | VARCHAR(50) | Patient.identifier | Medical Record Number | Synthea | `MRN-12345` |
| name_given | VARCHAR(100) | Patient.name.given | First name | Synthea | `John` |
| name_family | VARCHAR(100) | Patient.name.family | Last name | Synthea | `Smith` |
| birth_date | DATE | Patient.birthDate | Date of birth | Synthea | `1955-03-15` |
| gender | VARCHAR(20) | Patient.gender | Administrative gender | Synthea | `male`, `female` |
| deceased_boolean | BOOLEAN | Patient.deceasedBoolean | Death indicator | Synthea | `true`, `false` |
| deceased_datetime | TIMESTAMP | Patient.deceasedDateTime | Date/time of death | Synthea | `2023-06-01 14:30:00` |
| address_city | VARCHAR(100) | Patient.address.city | City of residence | Synthea | `Boston` |
| address_state | VARCHAR(50) | Patient.address.state | State of residence | Synthea | `Massachusetts` |
| address_postal_code | VARCHAR(20) | Patient.address.postalCode | ZIP code | Synthea | `02115` |
| marital_status | VARCHAR(50) | Patient.maritalStatus | Marital status | Synthea | `married`, `single` |

### 1.2 Smoking History (patients table - extended)

| Field Name | Data Type | FHIR Mapping | Description | Source | Valid Values |
|------------|-----------|--------------|-------------|--------|--------------|
| smoking_status | VARCHAR(50) | Observation (72166-2) | Current smoking status | Synthea | `current`, `former`, `never` |
| pack_years | DECIMAL(5,1) | Observation | Cumulative smoking exposure | Calculated | 0.0 - 999.9 |
| smoking_start_date | DATE | Observation | Date smoking began | Synthea | Date value |
| smoking_quit_date | DATE | Observation | Date smoking ceased | Synthea | Date value or NULL |

**Pack-Years Calculation:**
```
pack_years = (cigarettes_per_day / 20) × years_smoked
```

---

## 2. Clinical Conditions

### 2.1 Conditions Table

| Field Name | Data Type | FHIR Mapping | Description | Source | Example |
|------------|-----------|--------------|-------------|--------|---------|
| id | UUID | - | Internal unique identifier | System | UUID |
| fhir_id | VARCHAR(64) | Condition.id | FHIR resource identifier | Synthea | `urn:uuid:...` |
| patient_id | UUID | Condition.subject | Reference to patient | FK | UUID |
| code_system | VARCHAR(255) | Condition.code.system | Coding system | Synthea | `http://snomed.info/sct` |
| code_value | VARCHAR(50) | Condition.code.code | Clinical code | Synthea | `254637007` |
| code_display | VARCHAR(500) | Condition.code.display | Human readable name | Synthea | `Non-small cell lung cancer` |
| clinical_status | VARCHAR(50) | Condition.clinicalStatus | Current status | Synthea | `active`, `resolved`, `inactive` |
| verification_status | VARCHAR(50) | Condition.verificationStatus | Certainty level | Synthea | `confirmed`, `provisional` |
| category | VARCHAR(100) | Condition.category | Condition category | Synthea | `encounter-diagnosis` |
| severity | VARCHAR(50) | Condition.severity | Severity level | Synthea | `mild`, `moderate`, `severe` |
| onset_datetime | TIMESTAMP | Condition.onsetDateTime | When condition started | Synthea | Timestamp |
| abatement_datetime | TIMESTAMP | Condition.abatementDateTime | When condition ended | Synthea | Timestamp or NULL |
| recorded_date | DATE | Condition.recordedDate | When documented | Synthea | Date |

### 2.2 Lung Cancer-Specific Fields

| Field Name | Data Type | Description | Valid Values |
|------------|-----------|-------------|--------------|
| is_lung_cancer | BOOLEAN | Flag for lung cancer conditions | `true`, `false` |
| cancer_stage | VARCHAR(20) | TNM staging | `IA`, `IB`, `IIA`, `IIB`, `IIIA`, `IIIB`, `IV` |
| histology_type | VARCHAR(100) | Cancer cell type | `adenocarcinoma`, `squamous_cell`, `small_cell`, `large_cell` |

### 2.3 Lung Cancer SNOMED Codes

| SNOMED Code | Description | Category |
|-------------|-------------|----------|
| 254637007 | Non-small cell lung cancer | Primary Diagnosis |
| 254632001 | Small cell carcinoma of lung | Primary Diagnosis |
| 423121009 | Non-small cell lung cancer stage I | Staging |
| 423022009 | Non-small cell lung cancer stage II | Staging |
| 422968005 | Non-small cell lung cancer stage III | Staging |
| 423302008 | Non-small cell lung cancer stage IV | Staging |
| 254633006 | Adenocarcinoma of lung | Histology |
| 254635004 | Squamous cell carcinoma of lung | Histology |

---

## 3. Observations (Labs, Vitals, Imaging Results)

### 3.1 Observations Table

| Field Name | Data Type | FHIR Mapping | Description | Source |
|------------|-----------|--------------|-------------|--------|
| id | UUID | - | Internal identifier | System |
| fhir_id | VARCHAR(64) | Observation.id | FHIR identifier | Synthea |
| patient_id | UUID | Observation.subject | Patient reference | FK |
| encounter_id | UUID | Observation.encounter | Encounter reference | FK |
| code_system | VARCHAR(255) | Observation.code.system | Code system | Synthea |
| code_value | VARCHAR(50) | Observation.code.code | LOINC/SNOMED code | Synthea |
| code_display | VARCHAR(500) | Observation.code.display | Display name | Synthea |
| value_quantity | DECIMAL(10,4) | Observation.valueQuantity | Numeric value | Synthea |
| value_unit | VARCHAR(50) | Observation.valueQuantity.unit | Unit of measure | Synthea |
| value_string | TEXT | Observation.valueString | Text value | Synthea |
| effective_datetime | TIMESTAMP | Observation.effectiveDateTime | When observed | Synthea |

### 3.2 LDCT-Specific Observations

| Field Name | Data Type | Description | Valid Values |
|------------|-----------|-------------|--------------|
| is_ldct_result | BOOLEAN | LDCT screening result flag | `true`, `false` |
| lung_rads_category | VARCHAR(10) | Lung-RADS classification | `1`, `2`, `3`, `4A`, `4B`, `4X` |
| nodule_size_mm | DECIMAL(5,2) | Largest nodule diameter | 0.0 - 999.99 mm |

### 3.3 Lung-RADS Categories

| Category | Description | Management |
|----------|-------------|------------|
| 1 | Negative | Continue annual screening |
| 2 | Benign appearance | Continue annual screening |
| 3 | Probably benign | 6-month follow-up LDCT |
| 4A | Suspicious | 3-month follow-up or PET/CT |
| 4B | Suspicious | Chest CT with/without contrast, PET/CT |
| 4X | Very suspicious | Tissue sampling or surgical consultation |

### 3.4 Key LOINC Codes for Lung Cancer

| LOINC Code | Description | Category |
|------------|-------------|----------|
| 24357-6 | Chest CT | Imaging |
| 30746-2 | Lung CT | Imaging |
| 44667-4 | Pack years | Smoking History |
| 72166-2 | Tobacco smoking status | Smoking History |
| 1975-2 | Bilirubin, total | Lab |
| 2160-0 | Creatinine | Lab |
| 6690-2 | WBC count | Lab |

---

## 4. Procedures

### 4.1 Procedures Table

| Field Name | Data Type | FHIR Mapping | Description |
|------------|-----------|--------------|-------------|
| id | UUID | - | Internal identifier |
| fhir_id | VARCHAR(64) | Procedure.id | FHIR identifier |
| patient_id | UUID | Procedure.subject | Patient reference |
| code_system | VARCHAR(255) | Procedure.code.system | Code system |
| code_value | VARCHAR(50) | Procedure.code.code | CPT/SNOMED code |
| code_display | VARCHAR(500) | Procedure.code.display | Procedure name |
| status | VARCHAR(50) | Procedure.status | Procedure status |
| performed_datetime | TIMESTAMP | Procedure.performedDateTime | When performed |

### 4.2 Lung-Specific Procedure Codes

| Code | System | Description | Type |
|------|--------|-------------|------|
| 71275 | CPT | CT angiography, chest | Imaging |
| 71250 | CPT | CT thorax without contrast | LDCT Screening |
| 32480 | CPT | Lobectomy | Surgery |
| 32440 | CPT | Pneumonectomy | Surgery |
| 32405 | CPT | Lung biopsy, percutaneous | Biopsy |
| 31628 | CPT | Bronchoscopy with biopsy | Biopsy |

---

## 5. User & Search Data

### 5.1 Users Table

| Field Name | Data Type | Description | Constraints |
|------------|-----------|-------------|-------------|
| id | UUID | User identifier | PK |
| email | VARCHAR(255) | Email address | UNIQUE, NOT NULL |
| password_hash | VARCHAR(255) | Bcrypt hash | NOT NULL |
| name | VARCHAR(200) | Display name | |
| organization | VARCHAR(200) | Institution | |
| role | VARCHAR(50) | Access level | DEFAULT 'researcher' |
| is_active | BOOLEAN | Account status | DEFAULT TRUE |
| created_at | TIMESTAMP | Creation date | DEFAULT NOW() |
| last_login | TIMESTAMP | Last access | |

### 5.2 Search History Table

| Field Name | Data Type | Description |
|------------|-----------|-------------|
| id | UUID | Search identifier |
| user_id | UUID | FK to users |
| query_text | TEXT | Natural language query |
| query_type | VARCHAR(50) | Search type |
| parameters | JSONB | Structured parameters |
| result_count | INTEGER | Number of results |
| result_patient_ids | UUID[] | Matched patients |
| execution_time_ms | INTEGER | Query duration |
| created_at | TIMESTAMP | When executed |

### 5.3 Query Types

| Type | Description | Example |
|------|-------------|---------|
| natural_language | Free text query | "Find smokers over 55 with nodules" |
| structured | Form-based query | Filter by age, smoking status |
| mcp | MCP tool invocation | Claude/OpenAI tool call |
| sql | Direct SQL (admin) | Custom query |

---

## 6. Vector Embeddings

### 6.1 Patient Embeddings Table

| Field Name | Data Type | Description |
|------------|-----------|-------------|
| id | UUID | Embedding identifier |
| patient_id | UUID | FK to patients |
| embedding_type | VARCHAR(50) | Type of embedding |
| embedding | vector(1536) | OpenAI ada-002 vector |
| text_content | TEXT | Source text for embedding |
| created_at | TIMESTAMP | When generated |

### 6.2 Embedding Types

| Type | Description | Content |
|------|-------------|---------|
| summary | Patient summary | Demographics, conditions, key findings |
| conditions | All conditions | Concatenated condition descriptions |
| full_record | Complete record | All available data |
| smoking_history | Smoking details | Pack-years, status, timeline |

---

## 7. Data Quality Rules

### 7.1 Required Fields

| Table | Required Fields |
|-------|-----------------|
| patients | fhir_id, birth_date, gender |
| conditions | fhir_id, patient_id, code_value |
| observations | fhir_id, patient_id, code_value |
| users | email, password_hash |

### 7.2 Validation Rules

| Rule ID | Table | Field | Rule | Error |
|---------|-------|-------|------|-------|
| VAL-001 | patients | birth_date | birth_date <= current_date | Future birth date |
| VAL-002 | patients | pack_years | pack_years >= 0 | Negative pack years |
| VAL-003 | patients | smoking_quit_date | quit_date >= start_date | Invalid quit date |
| VAL-004 | conditions | onset_datetime | onset <= recorded_date | Onset after recording |
| VAL-005 | observations | lung_rads_category | IN ('1','2','3','4A','4B','4X') | Invalid Lung-RADS |

---

## 8. Synthea FHIR Data Mapping

### 8.1 FHIR Bundle Processing

```
Synthea FHIR Bundle
├── Patient                    → patients table
├── Condition[]                → conditions table
├── Observation[]              → observations table
├── Procedure[]                → procedures table
├── Encounter[]                → encounters table (future)
├── MedicationRequest[]        → medications table (future)
├── CarePlan[]                 → care_plans table (future)
└── Organization/Practitioner  → reference tables (future)
```

### 8.2 Key Synthea Modules for Lung Cancer

| Module | Description | Key Outputs |
|--------|-------------|-------------|
| lung_cancer | Primary cancer progression | Diagnosis, staging, treatment |
| smoker | Smoking status simulation | Pack-years, status changes |
| lung_cancer_screening | LDCT screening pathway | Lung-RADS results |

---

## Appendix A: FHIR Code Systems

| System | URL | Description |
|--------|-----|-------------|
| SNOMED CT | http://snomed.info/sct | Clinical terms |
| ICD-10-CM | http://hl7.org/fhir/sid/icd-10-cm | Diagnosis codes |
| LOINC | http://loinc.org | Lab & observation codes |
| CPT | http://www.ama-assn.org/go/cpt | Procedure codes |
| RxNorm | http://www.nlm.nih.gov/research/umls/rxnorm | Medication codes |

---

## Appendix B: Sample Queries

### Find high-risk patients (PostgreSQL)
```sql
SELECT p.id, p.name_given, p.name_family, p.pack_years, p.smoking_status
FROM patients p
WHERE p.pack_years >= 30
  AND p.smoking_status IN ('current', 'former')
  AND EXTRACT(YEAR FROM AGE(p.birth_date)) BETWEEN 55 AND 80
ORDER BY p.pack_years DESC;
```

### Find patients with lung nodules detected
```sql
SELECT p.id, p.name_given, p.name_family, o.lung_rads_category, o.nodule_size_mm
FROM patients p
JOIN observations o ON p.id = o.patient_id
WHERE o.is_ldct_result = TRUE
  AND o.lung_rads_category IN ('3', '4A', '4B', '4X')
ORDER BY o.nodule_size_mm DESC;
```

### Cohort with lung cancer diagnosis
```sql
SELECT p.id, p.name_given, p.name_family, c.code_display, c.cancer_stage, c.onset_datetime
FROM patients p
JOIN conditions c ON p.id = c.patient_id
WHERE c.is_lung_cancer = TRUE
  AND c.clinical_status = 'active'
ORDER BY c.onset_datetime DESC;
```
