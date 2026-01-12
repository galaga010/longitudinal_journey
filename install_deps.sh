#!/bin/bash

# Install packages in order to avoid conflicts

echo "Installing Django and core packages..."
pip install Django==5.0.1
pip install psycopg2-binary
pip install djangorestframework
pip install django-cors-headers
pip install django-environ
pip install django-filter
pip install djangorestframework-simplejwt

echo "Installing FastAPI and MCP..."
pip install fastmcp  # This will install compatible versions of fastapi, pydantic, etc.

echo "Installing data processing packages..."
pip install pgvector
pip install pandas
pip install numpy
pip install fhir.resources

echo "Installing utilities..."
pip install python-dotenv
pip install requests
pip install python-dateutil

echo "Installing testing packages..."
pip install pytest
pip install pytest-django

echo "Done! Checking Django..."
python -c "import django; print(f'✅ Django {django.get_version()} installed')"
python -c "import fastmcp; print('✅ FastMCP installed')"
python -c "import pgvector; print('✅ pgvector installed')"
