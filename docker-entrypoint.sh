#!/bin/sh
set -e

echo "Starting Lung Cancer EHR Platform..."

# Wait for PostgreSQL to be ready
echo "Waiting for PostgreSQL..."
until nc -z ${DB_HOST:-postgres} ${DB_PORT:-5432}; do
  echo "PostgreSQL is unavailable - sleeping"
  sleep 1
done
echo "PostgreSQL is ready!"

# Wait a bit more to ensure PostgreSQL is fully initialized
sleep 2

# Run migrations
echo "Running database migrations..."
python manage.py migrate --noinput || true

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput || true

# Create superuser if it doesn't exist (for development)
if [ "$DJANGO_SETTINGS_MODULE" = "config.settings.development" ]; then
  echo "Checking for superuser..."
  python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(email='admin@example.com').exists():
    User.objects.create_superuser(
        email='admin@example.com',
        first_name='Admin',
        last_name='User', 
        password='admin'
    )
    print('Superuser created: admin@example.com / admin')
else:
    print('Superuser already exists')
" || true
fi

# Load sample data (for development)
if [ "$LOAD_SAMPLE_DATA" = "true" ]; then
  echo "Loading sample data..."
  python scripts/load_synthea_data.py || true
fi

# Start the application
echo "Starting application with command: $@"
exec "$@"
