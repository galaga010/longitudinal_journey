#!/bin/bash
# Script to download Synthea sample data
#
# This downloads the pre-generated FHIR R4 data from Synthea's website
# For lung cancer specific data, you may want to generate your own using Synthea CLI

set -e

DATA_DIR="${1:-./data/synthea}"

echo "=============================================="
echo "Synthea Data Downloader"
echo "=============================================="
echo "Target directory: $DATA_DIR"

# Create directories
mkdir -p "$DATA_DIR/fhir"

# Option 1: Download pre-generated sample (1,000 patients)
echo ""
echo "Downloading Synthea sample data (FHIR R4 format)..."
echo "This contains ~1,000 general population patients."
echo ""

# Download from Synthea's sample data
SAMPLE_URL="https://synthetichealth.github.io/synthea-sample-data/downloads/latest/synthea_sample_data_fhir_r4_sep2019.zip"

cd "$DATA_DIR"

if command -v wget &> /dev/null; then
    wget -O synthea_sample.zip "$SAMPLE_URL" || {
        echo "Download failed. Please download manually from:"
        echo "$SAMPLE_URL"
        exit 1
    }
elif command -v curl &> /dev/null; then
    curl -L -o synthea_sample.zip "$SAMPLE_URL" || {
        echo "Download failed. Please download manually from:"
        echo "$SAMPLE_URL"
        exit 1
    }
else
    echo "Error: Neither wget nor curl found. Please install one of them."
    exit 1
fi

# Unzip
echo ""
echo "Extracting data..."
unzip -o synthea_sample.zip -d fhir/

# Clean up
rm synthea_sample.zip

echo ""
echo "=============================================="
echo "Download complete!"
echo "=============================================="
echo ""
echo "Data location: $DATA_DIR/fhir/"
echo ""
echo "To load this data into the database, run:"
echo "  python scripts/load_sample_data.py --data-dir $DATA_DIR"
echo ""
echo "For lung cancer specific data, consider generating your own:"
echo "  1. Clone Synthea: git clone https://github.com/synthetichealth/synthea.git"
echo "  2. Generate lung cancer patients:"
echo "     ./run_synthea -p 1000 -m lung_cancer"
echo ""