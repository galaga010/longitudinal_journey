#!/usr/bin/env python
"""
Script to load Synthea data into the database.

Usage:
    python scripts/load_sample_data.py [--limit N] [--data-dir PATH]
"""

import os
import sys
import argparse

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')

import django
django.setup()

from data_ingestion.synthea_loader import SyntheaLoader


def main():
    parser = argparse.ArgumentParser(description='Load Synthea FHIR data into database')
    parser.add_argument('--limit', type=int, help='Maximum number of patient files to load')
    parser.add_argument('--data-dir', type=str, help='Path to Synthea data directory')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Lung Cancer EHR Platform - Data Loader")
    print("=" * 60)
    
    loader = SyntheaLoader(data_dir=args.data_dir)
    
    print(f"\nData directory: {loader.data_dir}")
    print(f"Limit: {args.limit or 'No limit'}")
    print("\nStarting data load...\n")
    
    stats = loader.load_all(limit=args.limit)
    
    print("\n" + "=" * 60)
    print("Loading Complete!")
    print("=" * 60)
    print(f"Files processed: {stats['files_processed']}")
    print(f"Patients created: {stats['patients_created']}")
    print(f"Conditions created: {stats['conditions_created']}")
    print(f"Observations created: {stats['observations_created']}")
    print(f"Procedures created: {stats['procedures_created']}")
    print(f"Errors: {stats['errors']}")


if __name__ == '__main__':
    main()