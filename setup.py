#!/usr/bin/env python
"""
Quick setup script for the Longitudinal Journey project.

This script performs initial setup tasks:
1. Creates .env file from template
2. Creates database
3. Runs migrations
4. Creates superuser
5. Downloads sample data
6. Loads sample data
"""

import os
import sys
import subprocess
from pathlib import Path

# Colors for terminal output
GREEN = '\033[92m'
YELLOW = '\033[93m'
RED = '\033[91m'
RESET = '\033[0m'
BOLD = '\033[1m'

def print_header(message):
    """Print a formatted header."""
    print(f"\n{BOLD}{'='*60}{RESET}")
    print(f"{BOLD}{message}{RESET}")
    print(f"{BOLD}{'='*60}{RESET}")

def print_success(message):
    """Print a success message."""
    print(f"{GREEN}✓ {message}{RESET}")

def print_warning(message):
    """Print a warning message."""
    print(f"{YELLOW}⚠ {message}{RESET}")

def print_error(message):
    """Print an error message."""
    print(f"{RED}✗ {message}{RESET}")

def run_command(command, description):
    """Run a shell command."""
    print(f"\n{description}...")
    try:
        subprocess.run(command, shell=True, check=True)
        print_success(f"{description} complete")
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"{description} failed: {e}")
        return False

def main():
    """Main setup process."""
    print_header("🚀 Longitudinal Journey - Quick Setup")
    
    # Check Python version
    if sys.version_info < (3, 9):
        print_error("Python 3.9+ is required")
        sys.exit(1)
    
    # 1. Create .env file
    print("\n1️⃣ Setting up environment file...")
    if not Path('.env').exists():
        if Path('.env.example').exists():
            run_command('cp .env.example .env', 'Creating .env file')
            print_warning("Please edit .env file with your database credentials and API keys")
        else:
            print_error(".env.example not found")
    else:
        print_success(".env file already exists")
    
    # 2. Install dependencies
    print("\n2️⃣ Installing Python dependencies...")
    if run_command('pip install -r requirements.txt', 'Installing dependencies'):
        print_success("All dependencies installed")
    
    # 3. Check PostgreSQL
    print("\n3️⃣ Checking PostgreSQL...")
    print_warning("Make sure PostgreSQL is running and accessible")
    print("Default connection: postgres://postgres:postgres@localhost:5432/lung_cancer_ehr")
    
    # 4. Create database (if using default postgres user)
    print("\n4️⃣ Creating database...")
    create_db = input("Create database 'lung_cancer_ehr'? (y/n): ")
    if create_db.lower() == 'y':
        run_command(
            'psql -U postgres -c "CREATE DATABASE lung_cancer_ehr;"',
            'Creating database'
        )
        run_command(
            'psql -U postgres -d lung_cancer_ehr -c "CREATE EXTENSION IF NOT EXISTS vector;"',
            'Installing pgvector extension'
        )
    
    # 5. Run migrations
    print("\n5️⃣ Running database migrations...")
    if run_command('python manage.py makemigrations', 'Creating migrations'):
        run_command('python manage.py migrate', 'Applying migrations')
    
    # 6. Create superuser
    print("\n6️⃣ Creating admin user...")
    create_super = input("Create superuser account? (y/n): ")
    if create_super.lower() == 'y':
        run_command('python manage.py createsuperuser', 'Creating superuser')
    
    # 7. Download sample data
    print("\n7️⃣ Setting up sample data...")
    download_data = input("Download Synthea sample data? (y/n): ")
    if download_data.lower() == 'y':
        os.chmod('scripts/download_synthea.sh', 0o755)
        run_command('cd scripts && ./download_synthea.sh', 'Downloading Synthea data')
    
    # 8. Load sample data
    load_data = input("Load sample data into database? (y/n): ")
    if load_data.lower() == 'y':
        run_command('python scripts/load_synthea_data.py', 'Loading sample data')
    
    # Print summary
    print_header("✅ Setup Complete!")
    
    print("\n📋 Next Steps:")
    print("1. Edit .env file with your settings")
    print("2. Start Django development server:")
    print("   python manage.py runserver")
    print("3. Start FastAPI server (in another terminal):")
    print("   cd api && uvicorn main:app --reload --port 8001")
    print("4. Start MCP server (in another terminal):")
    print("   python mcp_server/server.py")
    print("\n5. Access the application:")
    print("   - Django Admin: http://localhost:8000/admin")
    print("   - FastAPI Docs: http://localhost:8001/docs")
    print("   - MCP Server: http://localhost:8002")
    
    print("\n📚 Documentation:")
    print("   - Project Architecture: PROJECT_ARCHITECTURE.md")
    print("   - Implementation Plan: IMPLEMENTATION_PLAN.md")
    print("   - Data Dictionary: data_dictionary.md")
    
    print(f"\n{GREEN}Happy coding! 🎉{RESET}")

if __name__ == '__main__':
    main()
