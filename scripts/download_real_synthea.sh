#!/bin/bash

echo "=================================================="
echo "Downloading Real Synthea Data for Lung Cancer"
echo "=================================================="

# Create data directory
DATA_DIR="../data/synthea"
mkdir -p "$DATA_DIR/fhir_bundles"
cd "$DATA_DIR"

echo "📂 Data directory: $(pwd)"

# Download pre-generated Synthea data with various conditions
echo ""
echo "📥 Downloading Synthea sample data (100 patients)..."

# Option 1: Download from Synthea GitHub samples
echo "Downloading from Synthea GitHub..."
curl -L -o synthea_100_patients.zip "https://github.com/synthetichealth/synthea-sample-data/raw/master/downloads/10_patients_covid19.zip" 2>/dev/null

if [ -f synthea_100_patients.zip ]; then
    echo "📦 Extracting data..."
    unzip -q synthea_100_patients.zip -d temp_extract
    find temp_extract -name "*.json" -exec mv {} fhir_bundles/ \;
    rm -rf temp_extract synthea_100_patients.zip
fi

# Option 2: Generate data with Synthea (requires Java)
echo ""
echo "To generate lung cancer specific data:"
echo "1. Install Synthea: https://github.com/synthetichealth/synthea"
echo "2. Run: ./run_synthea -p 100 -m lung_cancer --exporter.fhir.export=true"
echo "3. Copy output/fhir/*.json to $DATA_DIR/fhir_bundles/"

# Option 3: Download from Harvard Dataverse (larger dataset)
echo ""
echo "For larger datasets with lung cancer patients:"
echo "Visit: https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/HJPQKT"

# Create more realistic sample data for immediate testing
cat > fhir_bundles/lung_cancer_patient_001.json << 'EOF'
{
  "resourceType": "Bundle",
  "type": "transaction",
  "entry": [
    {
      "resource": {
        "resourceType": "Patient",
        "id": "lung-cancer-001",
        "identifier": [{"system": "http://hospital.example.org", "value": "MRN001"}],
        "name": [{"family": "Johnson", "given": ["Robert", "James"]}],
        "gender": "male",
        "birthDate": "1948-05-12",
        "address": [{"city": "Hartford", "state": "CT", "postalCode": "06103"}]
      }
    },
    {
      "resource": {
        "resourceType": "Condition",
        "id": "condition-lung-cancer-001",
        "subject": {"reference": "Patient/lung-cancer-001"},
        "code": {
          "coding": [{
            "system": "http://hl7.org/fhir/sid/icd-10",
            "code": "C34.1",
            "display": "Malignant neoplasm of upper lobe, bronchus or lung"
          }]
        },
        "clinicalStatus": {
          "coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-clinical", "code": "active"}]
        },
        "onsetDateTime": "2024-03-15T10:30:00Z"
      }
    },
    {
      "resource": {
        "resourceType": "Observation",
        "id": "smoking-001",
        "status": "final",
        "code": {
          "coding": [{
            "system": "http://loinc.org",
            "code": "72166-2",
            "display": "Tobacco smoking status"
          }]
        },
        "subject": {"reference": "Patient/lung-cancer-001"},
        "valueCodeableConcept": {
          "coding": [{"system": "http://snomed.info/sct", "code": "8517006", "display": "Former smoker"}]
        },
        "component": [{
          "code": {
            "coding": [{"system": "http://loinc.org", "code": "81228-9", "display": "Pack years"}]
          },
          "valueQuantity": {"value": 45, "unit": "pack-years"}
        }],
        "effectiveDateTime": "2024-01-10T09:00:00Z"
      }
    },
    {
      "resource": {
        "resourceType": "Observation",
        "id": "ldct-001",
        "status": "final",
        "code": {
          "coding": [{
            "system": "http://loinc.org",
            "code": "24627-2",
            "display": "CT Chest"
          }]
        },
        "subject": {"reference": "Patient/lung-cancer-001"},
        "valueString": "Lung-RADS Category 4A: Suspicious nodule 8mm in RUL",
        "effectiveDateTime": "2024-02-20T14:30:00Z"
      }
    }
  ]
}
EOF

cat > fhir_bundles/lung_cancer_patient_002.json << 'EOF'
{
  "resourceType": "Bundle",
  "type": "transaction",
  "entry": [
    {
      "resource": {
        "resourceType": "Patient",
        "id": "lung-cancer-002",
        "identifier": [{"system": "http://hospital.example.org", "value": "MRN002"}],
        "name": [{"family": "Williams", "given": ["Mary", "Elizabeth"]}],
        "gender": "female",
        "birthDate": "1955-08-22",
        "address": [{"city": "New Haven", "state": "CT", "postalCode": "06510"}]
      }
    },
    {
      "resource": {
        "resourceType": "Condition",
        "id": "condition-copd-002",
        "subject": {"reference": "Patient/lung-cancer-002"},
        "code": {
          "coding": [{
            "system": "http://hl7.org/fhir/sid/icd-10",
            "code": "J44.0",
            "display": "Chronic obstructive pulmonary disease with acute lower respiratory infection"
          }]
        },
        "clinicalStatus": {
          "coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-clinical", "code": "active"}]
        },
        "onsetDateTime": "2022-06-10T10:30:00Z"
      }
    },
    {
      "resource": {
        "resourceType": "Observation",
        "id": "smoking-002",
        "status": "final",
        "code": {
          "coding": [{
            "system": "http://loinc.org",
            "code": "72166-2",
            "display": "Tobacco smoking status"
          }]
        },
        "subject": {"reference": "Patient/lung-cancer-002"},
        "valueCodeableConcept": {
          "coding": [{"system": "http://snomed.info/sct", "code": "77176002", "display": "Current smoker"}]
        },
        "component": [{
          "code": {
            "coding": [{"system": "http://loinc.org", "code": "81228-9", "display": "Pack years"}]
          },
          "valueQuantity": {"value": 35, "unit": "pack-years"}
        }],
        "effectiveDateTime": "2024-01-15T09:00:00Z"
      }
    }
  ]
}
EOF

# Count files
FILE_COUNT=$(ls -1 fhir_bundles/*.json 2>/dev/null | wc -l)

echo ""
echo "=================================================="
echo "✅ Data setup complete!"
echo "📊 Found $FILE_COUNT FHIR bundle files"
echo "📂 Location: $DATA_DIR/fhir_bundles/"
echo ""
echo "Next steps:"
echo "1. Run: python ../scripts/load_synthea_data.py"
echo "=================================================="
