# Lung Cancer EHR Platform

A data platform for clinical lung cancer data with LLM-powered search and cohort analysis.

## Features

- **Patient search and filtering** by smoking status, pack-years, LDCT eligibility, cancer stage.
- **AI chat**: OpenAI-powered natural language queries (toggleable).
- **MCP integration**: Local Claude + MCP for advanced data analysis.
- **Audit trail**: Search history and saved cohorts.
- **Docker support**: One-command local setup.

## Quick start

### Local development

```bash
git clone https://github.com/your-username/longitudinal_journey
cd longitudinal_journey
cp .env.example .env
# Edit .env with your secrets
docker-compose up -d
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/api/docs/

### Deployment to Vercel (frontend-only)

1. **Install Vercel CLI**
   ```bash
   npm i -g vercel
   ```

2. **Login**
   ```bash
   vercel login
   ```

3. **Deploy frontend**
   ```bash
   cd lung-ehr-ui
   npm run build
   vercel --prod
   ```

4. **Configure backend URL**
   - In Vercel dashboard, set environment variable `REACT_APP_API_URL` to your backend URL.
   - Example: `https://your-backend.onrender.com/api`

### Backend deployment options

- **Render**: Free tier for Django/Postgres (see DEPLOYMENT.md).
- **Railway**: Similar to Render with database.
- **Heroku**: Requires pgvector add-on or external DB.

## Architecture

- **Frontend**: React + Vite + TailwindCSS.
- **Backend**: Django + DRF + PostgreSQL + pgvector.
- **AI**: OpenAI API (web chat) + Claude MCP (local dev).
- **MCP Server**: FastMCP exposing EHR tools to Claude.

## Testing

```bash
# Run integration tests
pytest tests/test_integration_workflow.py -v

# Run with coverage
pytest tests/test_integration_workflow.py --cov=apps --cov-report=html
```

## Documentation

- [API contract](openapi.yaml)
- [Testing guide](TESTING.md)
- [Deployment guide](DEPLOYMENT.md)
- [AI/MCP usage](AGENTS.md)

## License

MIT
# - Download sample data
# - Run initial migrations
```

## 🏗️ Architecture

### Technology Stack
- **Backend**: Django 5.0 + FastAPI
- **Database**: PostgreSQL 16 with pgvector
- **MCP Server**: FastMCP for LLM integration
- **Frontend**: React + TypeScript (in development)
- **AI/ML**: OpenAI embeddings, RAG pipeline

### Key Components

```
┌─────────────────────────────────────┐
│       LLM Clients (Claude/OpenAI)   │
└─────────────▲───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│         MCP Server (FastMCP)        │
│  Tools: search, cohort, statistics  │
└─────────────▲───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│      FastAPI Gateway (:8001)        │
│    Authentication, Rate Limiting    │
└─────────────▲───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│      Django Backend (:8000)         │
│   Models, ORM, Admin, Business Logic│
└─────────────▲───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│     PostgreSQL + pgvector           │
│  Patient, Clinical, Vector Data     │
└─────────────────────────────────────┘
```

## 📊 Data Sources

### Primary (POC): Synthea
- Synthetic patients with realistic disease progression
- Includes smoking history, LDCT scans, lung cancer diagnoses
- FHIR R4 compliant format
- No IRB required

### Future Integration
- **MIMIC-IV**: Real ICU data (requires credentialing)
- **NLST**: National Lung Screening Trial data
- **ClinicalTrials.gov**: Active trial information
- **OpenFDA**: Drug safety data

## 🛠️ MCP Server Tools

The MCP server provides these tools for LLM interaction:

1. **search_patients** - Find patients by clinical criteria
2. **build_cohort** - Create research cohorts with inclusion/exclusion criteria
3. **get_statistics** - Calculate population statistics
4. **retrieve_documents** - Get patient clinical documents
5. **generate_patient_timeline** - Create chronological event timeline

### Example MCP Usage with Claude Desktop

```json
{
  "mcpServers": {
    "lung-cancer-ehr": {
      "command": "python",
      "args": ["/path/to/mcp_server/server.py"],
      "env": {}
    }
  }
}
```

## 🔧 Development

### Running Services

```bash
# Terminal 1: Django server
python manage.py runserver

# Terminal 2: FastAPI gateway
uvicorn api.main:app --reload --port 8001

# Terminal 3: MCP server
python mcp_server/server.py

# Terminal 4: Frontend (coming soon)
cd frontend && npm start
```

### Database Management

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Load sample data
python scripts/load_synthea_data.py

# Create admin user
python manage.py createsuperuser
```

## 📈 Core Features

### ✅ Implemented
- FHIR-compliant data models (Patient, Condition, Observation, Procedure)
- Smoking history tracking with pack-years calculation
- LDCT eligibility assessment per USPSTF guidelines
- Lung cancer staging (TNM) and histology tracking
- MCP server for LLM integration
- Search history and cohort management
- Synthea data ingestion pipeline

### 🚧 In Progress
- React frontend with search interface
- RAG pipeline with pgvector embeddings
- External API integrations (ClinicalTrials.gov, OpenFDA)
- Advanced cohort analytics
- Data export functionality

### 📋 Planned
- DICOM image integration
- Genomic data support (EGFR, ALK, ROS1, PD-L1)
- Clinical trial matching
- Predictive risk models
- Multi-site federation

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=apps --cov-report=html

# Run specific test suite
pytest tests/unit/
pytest tests/integration/
pytest tests/functional/
```

## 📚 Data Model Highlights

### Patient Model
- Demographics with smoking history
- Pack-years calculation
- LDCT eligibility flags
- Cancer staging information
- Clinical trial enrollment tracking

### Observation Model
- Lab results with reference ranges
- LDCT scan results with Lung-RADS categories
- Pulmonary function tests
- Biomarker results
- Genetic testing results

### Condition Model
- ICD-10/SNOMED-CT coding
- TNM staging for cancer
- Histology and grade tracking
- Genetic marker status

## 🔒 Security & Compliance

- **IEC 62304** compliant architecture
- **21 CFR Part 11** audit logging
- JWT-based authentication
- Role-based access control (RBAC)
- PHI de-identification
- Comprehensive audit trails

## 📖 Documentation

- [Project Architecture](PROJECT_ARCHITECTURE.md) - Detailed system design
- [Implementation Plan](IMPLEMENTATION_PLAN.md) - Development roadmap
- [Data Dictionary](data_dictionary.md) - Field definitions
- [API Documentation](http://localhost:8001/docs) - FastAPI OpenAPI spec

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see LICENSE file for details.

## 🙏 Acknowledgments

- Synthea for synthetic patient data generation
- MITRE for FHIR standards implementation
- FastMCP for MCP server framework
- Django and FastAPI communities

## 💬 Support

For questions or issues:
- Open a GitHub issue
- Contact: [your-email@example.com]

## 🚦 Project Status

**Current Phase**: MVP Development
**Target Completion**: Q1 2025
**Production Readiness**: Alpha

---

Built with ❤️ for advancing lung cancer research through intelligent data systems.
