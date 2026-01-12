# Deployment Guide

This document explains how to deploy the lung cancer EHR platform.

## Prerequisites

- Python 3.10+
- PostgreSQL with pgvector extension
- Docker and docker-compose (recommended)
- Environment variables for secrets (see `.env.example`)

## Option 1: Docker Compose (recommended)

1. **Copy environment template**
   ```bash
   cp .env.example .env
   # Edit .env with your secrets
   ```

2. **Start services**
   ```bash
   docker-compose up -d
   ```

3. **Run migrations**
   ```bash
   docker-compose exec backend python manage.py migrate
   ```

4. **Create superuser (optional)**
   ```bash
   docker-compose exec backend python manage.py createsuperuser
   ```

5. **Access**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - Adminer (DB UI): http://localhost:8080

## Option 2: Manual deployment

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment**
   ```bash
   export DATABASE_URL="postgresql://user:pass@host:port/dbname"
   export OPENAI_API_KEY="your-key"
   export SECRET_KEY="your-secret"
   export LLM_ENABLED="true"
   ```

3. **Run migrations**
   ```bash
   python manage.py migrate
   ```

4. **Collect static files**
   ```bash
   python manage.py collectstatic --noinput
   ```

5. **Start server**
   ```bash
   # Production
   gunicorn config.wsgi:application --bind 0.0.0.0:8000

   # Development
   python manage.py runserver 0.0.0.0:8000
   ```

## Option 3: Vercel (frontend-only, free)

1. **Install Vercel CLI**
   ```bash
   npm i -g vercel
   ```

2. **Login and link project**
   ```bash
   cd lung-ehr-ui
   vercel login
   vercel link
   ```

3. **Build and deploy**
   ```bash
   npm run build
   vercel --prod
   ```

4. **Set backend URL in Vercel dashboard**
   - Go to Vercel project > Settings > Environment Variables.
   - Add `REACT_APP_API_URL` pointing to your deployed backend.
   - Example: `https://your-backend.onrender.com/api`

**Result**: Your React frontend will be live at `https://your-app.vercel.app`.

## Option 4: Backend deployment options

| Variable | Required | Description |
|----------|-----------|-------------|
| `DATABASE_URL` | Yes | PostgreSQL connection string |
| `SECRET_KEY` | Yes | Django secret key |
| `OPENAI_API_KEY` | No | OpenAI API key for chat |
| `LLM_ENABLED` | No | Enable/disable OpenAI chat (`true`/`false`) |
| `DEBUG` | No | Enable debug mode (`true`/`false`) |

## Health checks

- Backend health: `GET /api/health/`
- Database connectivity: included in health endpoint

## Security notes

- Never commit `.env` files.
- Use strong `SECRET_KEY` in production.
- Set `DEBUG=false` in production.
- Use HTTPS in production.
