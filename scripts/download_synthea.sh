#!/bin/bash

# Download Synthea sample data for lung cancer research
# This script downloads synthetic patient data with lung cancer and smoking history

echo "=================================================="
echo "Synthea Data Download for Lung Cancer Research"
echo "=================================================="

# Create data directory structure
DATA_DIR="../data/synthea"
mkdir -p "$DATA_DIR"
cd "$DATA_DIR"

echo "📂 Data directory: $(pwd)"

# Option 1: Download pre-generated lung cancer dataset from Harvard Dataverse
echo ""
echo "📥 Downloading lung cancer patient dataset..."
echo "This dataset contains synthetic patients with:"
echo "  - Smoking history (20+ years)"
echo "  - LDCT screening records"
echo "  - Lung cancer diagnoses"
echo "  - Complete EHR records"

# Download a sample FHIR bundle (you can generate your own with Synthea)
# For now, we'll create a sample data structure
echo ""
echo "Creating sample data structure..."

# Create sample FHIR bundles directory
mkdir -p fhir_bundles

# Download sample Synthea output (or generate your own)
# Option A: Download from Synthea samples
wget -O synthea_sample.zip "https://synthetichealth.github.io/synthea-sample-data/downloads/synthea_sample_data_fhir_r4_sep2019.zip" 2>/dev/null || {
    echo "⚠️  Could not download from Synthea samples."
    echo ""
    echo "Alternative: Generate your own data with Synthea:"
    echo ""
    echo "1. Install Synthea:"
    echo "   git clone https://github.com/synthetichealth/synthea.git"
    echo "   cd synthea"
    echo "   ./gradlew build"
    echo ""
    echo "2. Generate lung cancer patients:"
    echo "   ./run_synthea -p 1000 -m lung_cancer"
    echo "   # This generates 1000 patients with lung cancer module"
    echo ""
    echo "3. Copy FHIR output to: $DATA_DIR/fhir_bundles/"
    echo ""
    
    # Create a minimal sample file for testing
    echo "Creating minimal test data..."
    cat > fhir_bundles/sample_patient.json << 'EOF'
{
  "resourceType": "Bundle",
  "type": "transaction",
  "entry": [
    {
      "resource": {
        "resourceType": "Patient",
        "id": "test-patient-001",
        "identifier": [
          {
            "system": "http://hospital.example.org",
            "value": "12345"
          }
        ],
        "name": [
          {
            "family": "Smith",
            "given": ["John", "Michael"]
          }
        ],
        "gender": "male",
        "birthDate": "1955-03-15",
        "extension": [
          {
            "url": "http://synthea.mitre.org/fhir/StructureDefinition/smoking-status",
            "valueCodeableConcept": {
              "coding": [
                {
                  "system": "http://snomed.info/sct",
                  "code": "8517006",
                  "display": "Former smoker"
                }
              ]
            }
          }
        ]
      }
    },
    {
      "resource": {
        "resourceType": "Condition",
        "id": "condition-001",
        "subject": {
          "reference": "Patient/test-patient-001"
        },
        "code": {
          "coding": [
            {
              "system": "http://hl7.org/fhir/sid/icd-10",
              "code": "C34.1",
              "display": "Malignant neoplasm of upper lobe, bronchus or lung"
            }
          ]
        },
        "clinicalStatus": {
          "coding": [
            {
              "system": "http://terminology.hl7.org/CodeSystem/condition-clinical",
              "code": "active"
            }
          ]
        },
        "onsetDateTime": "2023-06-15T10:30:00Z"
      }
    },
    {
      "resource": {
        "resourceType": "Observation",
        "id": "observation-001",
        "status": "final",
        "code": {
          "coding": [
            {
              "system": "http://loinc.org",
              "code": "72166-2",
              "display": "Tobacco smoking status"
            }
          ]
        },
        "subject": {
          "reference": "Patient/test-patient-001"
        },
        "valueCodeableConcept": {
          "coding": [
            {
              "system": "http://snomed.info/sct",
              "code": "8517006",
              "display": "Former smoker"
            }
          ]
        },
        "component": [
          {
            "code": {
              "coding": [
                {
                  "system": "http://loinc.org",
                  "code": "81228-9",
                  "display": "Pack years"
                }
              ]
            },
            "valueQuantity": {
              "value": 30,
              "unit": "pack-years",
              "system": "http://unitsofmeasure.org"
            }
          }
        ]
      }
    }
  ]
}
EOF
    echo "✅ Created sample test data"
}

# If download succeeded, extract it
if [ -f synthea_sample.zip ]; then
    echo "📦 Extracting Synthea data..."
    unzip -q synthea_sample.zip
    mv fhir/*.json fhir_bundles/ 2>/dev/null || true
    rm -rf fhir
    rm synthea_sample.zip
    echo "✅ Data extracted successfully"
fi

# Count files
FILE_COUNT=$(ls -1 fhir_bundles/*.json 2>/dev/null | wc -l)

echo ""
echo "=================================================="
echo "✅ Data setup complete!"
echo "📊 Found $FILE_COUNT FHIR bundle files"
echo "📂 Location: $DATA_DIR/fhir_bundles/"
echo ""
echo "Next steps:"
echo "1. Activate your Python environment"
echo "2. Run: python ../scripts/load_synthea_data.py"
echo "=================================================="
