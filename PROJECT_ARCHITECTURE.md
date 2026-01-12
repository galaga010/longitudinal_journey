# Lung Cancer Clinical Data Intelligence Platform

## Executive Summary

This platform accelerates clinical trial data collection by providing a unified system for ingesting, indexing, and querying longitudinal clinical and genomic data related to lung cancer. The system integrates with national disease registries, supports cross-referencing of EHR data, and provides LLM-powered natural language querying through MCP (Model Context Protocol) integration.

---

## 1. Data Sources Analysis

### 1.1 Recommended Primary Data Source: Synthea (POC)

**Why Synthea for Your POC:**
- **No Access Restrictions**: Unlike MIMIC-IV or NLST (which require credentialing/IRB approval), Synthea data is immediately available
- **Lung Cancer Module**: Pre-built lung cancer disease progression models with smoking history
- **FHIR-Native**: Outputs HL7 FHIR R4 format - industry standard for EHR interoperability
- **Customizable**: Can generate specific cohorts (e.g., smokers 20+ years)
- **Scalable**: Generate 1,000 to 1,000,000+ patients as needed

**Download Options:**
1. Pre-generated datasets: https://synthea.mitre.org/downloads
2. Harvard Dataverse (30K-150K lung cancer patients): https://dataverse.harvard.edu/dataverse/synthetic-patient-data-ml
3. Generate custom cohorts using Synthea CLI

### 1.2 Secondary Data Sources (Future Integration)

| Source | Description | Access Level | Data Type |
|--------|-------------|--------------|-----------|
| **NLST** | 53,454 heavy smokers with LDCT scans | Application Required | Clinical + Imaging |
| **MIMIC-IV** | ICU EHR data from Beth Israel | Credentialed Access | EHR + Notes |
| **ClinicalTrials.gov API** | Active lung cancer trials | Public API | Trial Metadata |
| **NCI SEER** | Cancer statistics/registries | Public | Epidemiology |
| **OpenFDA** | Drug adverse events | Public API | Drug Safety |

### 1.3 Smoking-Specific Data Elements (Synthea)

Synthea's lung cancer module captures:
- Smoking status: current/former/never
- Pack-years calculation
- Smoking start/quit dates
- LDCT screening eligibility
- Lung cancer progression stages
- Treatment protocols (chemo, radiation, surgery)

---

## 2. System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           PRESENTATION LAYER                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐          │
│  │   React/Next.js  │  │   Claude Desktop │  │   OpenAI/Claude  │          │
│  │   Web Frontend   │  │   MCP Client     │  │   API Clients    │          │
│  └────────┬─────────┘  └────────┬─────────┘  └────────┬─────────┘          │
│           │                     │                     │                     │
└───────────┼─────────────────────┼─────────────────────┼─────────────────────┘
            │                     │                     │
┌───────────┼─────────────────────┼─────────────────────┼─────────────────────┐
│           │              API GATEWAY LAYER            │                     │
├───────────┼─────────────────────┼─────────────────────┼─────────────────────┤
│  ┌────────▼─────────────────────▼─────────────────────▼────────┐            │
│  │                      FastAPI Gateway                        │            │
│  │  • Authentication (JWT)  • Rate Limiting  • Request Routing │            │
│  └────────────────────────────┬────────────────────────────────┘            │
│                               │                                             │
└───────────────────────────────┼─────────────────────────────────────────────┘
                                │
┌───────────────────────────────┼─────────────────────────────────────────────┐
│                        APPLICATION LAYER                                     │
├───────────────────────────────┼─────────────────────────────────────────────┤
│  ┌────────────────────────────▼────────────────────────────────┐            │
│  │                    Django Backend                           │            │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │            │
│  │  │ User Mgmt   │  │ Search Hist │  │ Data Ingest │         │            │
│  │  │ App         │  │ App         │  │ App         │         │            │
│  │  └─────────────┘  └─────────────┘  └─────────────┘         │            │
│  └─────────────────────────────────────────────────────────────┘            │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────┐            │
│  │                    MCP Server (FastMCP)                     │            │
│  │  • Patient Search Tool    • Cohort Builder Tool             │            │
│  │  • Document Retriever     • Statistics Tool                 │            │
│  └─────────────────────────────────────────────────────────────┘            │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────┐            │
│  │                    RAG Pipeline                             │            │
│  │  • Document Chunking      • Embedding Generation            │            │
│  │  • Vector Search          • Context Assembly                │            │
│  └─────────────────────────────────────────────────────────────┘            │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘
                                │
┌───────────────────────────────┼──────────────────────────────────────────────┐
│                         DATA LAYER                                           │
├───────────────────────────────┼──────────────────────────────────────────────┤
│  ┌────────────────────────────▼────────────────────────────────┐             │
│  │                    PostgreSQL Database                      │             │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │             │
│  │  │ Patient     │  │ Condition   │  │ User/Search │         │             │
│  │  │ Records     │  │ Records     │  │ History     │         │             │
│  │  └─────────────┘  └─────────────┘  └─────────────┘         │             │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │             │
│  │  │ Observation │  │ Procedure   │  │ Medication  │         │             │
│  │  │ Records     │  │ Records     │  │ Records     │         │             │
│  │  └─────────────┘  └─────────────┘  └─────────────┘         │             │
│  └─────────────────────────────────────────────────────────────┘             │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────┐             │
│  │              pgvector Extension (Embeddings)                │             │
│  │  • Patient Summary Vectors  • Condition Embeddings          │             │
│  └─────────────────────────────────────────────────────────────┘             │
│                                                                               │
└───────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Technology Stack

### Backend Framework Decision: Django + FastAPI Hybrid

| Component | Technology | Rationale |
|-----------|------------|-----------|
| **Core Backend** | Django 5.x | ORM, Admin, Auth, Migrations - IEC 62304 traceability |
| **API Layer** | FastAPI | Async performance, OpenAPI spec, Pydantic validation |
| **MCP Server** | FastMCP | Your existing experience, clean tool definition |
| **Database** | PostgreSQL 16 | Your team's expertise, pgvector support |
| **Vector Store** | pgvector | No additional infrastructure, native PostgreSQL |
| **Task Queue** | Celery + Redis | Async data ingestion, background processing |
| **Frontend** | React + TypeScript | Modern SPA with type safety |
| **Testing** | pytest + pytest-django | ISTQB-aligned test organization |

### Why NOT Docker Initially

Per your preference, we'll use native Python virtual environments:
- Django's `runserver` for development
- PostgreSQL native installation
- `venv` for dependency isolation

Docker can be added later for production deployment if needed.

---

## 4. Database Schema (FHIR-Aligned)

```sql
-- Core Patient Table (FHIR Patient Resource)
CREATE TABLE patients (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    fhir_id VARCHAR(64) UNIQUE NOT NULL,
    identifier_mrn VARCHAR(50),
    name_given VARCHAR(100),
    name_family VARCHAR(100),
    birth_date DATE,
    gender VARCHAR(20),
    deceased_boolean BOOLEAN DEFAULT FALSE,
    deceased_datetime TIMESTAMP,
    address_city VARCHAR(100),
    address_state VARCHAR(50),
    address_postal_code VARCHAR(20),
    marital_status VARCHAR(50),
    
    -- Smoking-specific fields
    smoking_status VARCHAR(50),  -- current, former, never
    pack_years DECIMAL(5,1),
    smoking_start_date DATE,
    smoking_quit_date DATE,
    
    -- Audit fields
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    source_dataset VARCHAR(100)
);

-- Conditions Table (FHIR Condition Resource)
CREATE TABLE conditions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    fhir_id VARCHAR(64) UNIQUE NOT NULL,
    patient_id UUID REFERENCES patients(id),
    
    -- Clinical coding
    code_system VARCHAR(255),  -- SNOMED-CT, ICD-10
    code_value VARCHAR(50),
    code_display VARCHAR(500),
    
    -- Clinical details
    clinical_status VARCHAR(50),  -- active, resolved, inactive
    verification_status VARCHAR(50),
    category VARCHAR(100),
    severity VARCHAR(50),
    
    -- Temporal
    onset_datetime TIMESTAMP,
    abatement_datetime TIMESTAMP,
    recorded_date DATE,
    
    -- Lung cancer specific
    is_lung_cancer BOOLEAN DEFAULT FALSE,
    cancer_stage VARCHAR(20),
    histology_type VARCHAR(100),
    
    created_at TIMESTAMP DEFAULT NOW()
);

-- Observations Table (FHIR Observation Resource)
CREATE TABLE observations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    fhir_id VARCHAR(64) UNIQUE NOT NULL,
    patient_id UUID REFERENCES patients(id),
    encounter_id UUID,
    
    -- Coding
    code_system VARCHAR(255),
    code_value VARCHAR(50),
    code_display VARCHAR(500),
    
    -- Values
    value_quantity DECIMAL(10,4),
    value_unit VARCHAR(50),
    value_string TEXT,
    value_codeable_concept VARCHAR(255),
    
    -- Temporal
    effective_datetime TIMESTAMP,
    issued TIMESTAMP,
    
    -- LDCT specific
    is_ldct_result BOOLEAN DEFAULT FALSE,
    lung_rads_category VARCHAR(10),
    nodule_size_mm DECIMAL(5,2),
    
    created_at TIMESTAMP DEFAULT NOW()
);

-- Procedures Table
CREATE TABLE procedures (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    fhir_id VARCHAR(64) UNIQUE NOT NULL,
    patient_id UUID REFERENCES patients(id),
    
    code_system VARCHAR(255),
    code_value VARCHAR(50),
    code_display VARCHAR(500),
    
    status VARCHAR(50),
    performed_datetime TIMESTAMP,
    
    -- Lung-specific
    is_lung_procedure BOOLEAN DEFAULT FALSE,
    procedure_type VARCHAR(100),  -- biopsy, resection, LDCT
    
    created_at TIMESTAMP DEFAULT NOW()
);

-- User Management
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(200),
    organization VARCHAR(200),
    role VARCHAR(50) DEFAULT 'researcher',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    last_login TIMESTAMP
);

-- Search History
CREATE TABLE search_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    query_text TEXT NOT NULL,
    query_type VARCHAR(50),  -- natural_language, structured, mcp
    parameters JSONB,
    result_count INTEGER,
    result_patient_ids UUID[],
    execution_time_ms INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Saved Results
CREATE TABLE saved_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    search_id UUID REFERENCES search_history(id),
    name VARCHAR(200),
    description TEXT,
    cohort_definition JSONB,
    patient_ids UUID[],
    is_public BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Vector embeddings for RAG
CREATE TABLE patient_embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID REFERENCES patients(id),
    embedding_type VARCHAR(50),  -- summary, conditions, full_record
    embedding vector(1536),  -- OpenAI ada-002 dimensions
    text_content TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_patient_embeddings_vector ON patient_embeddings 
    USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
```

---

## 5. Project Structure

```
lung-cancer-ehr-platform/
├── README.md
├── PROJECT_ARCHITECTURE.md
├── requirements.txt
├── setup.py
├── .env.example
├── .gitignore
│
├── config/                          # Django project settings
│   ├── __init__.py
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── development.py
│   │   ├── production.py
│   │   └── testing.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── apps/                            # Django applications
│   ├── __init__.py
│   │
│   ├── patients/                    # Patient data management
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   ├── urls.py
│   │   ├── admin.py
│   │   └── tests/
│   │
│   ├── conditions/                  # Condition/diagnosis management
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   └── tests/
│   │
│   ├── observations/                # Lab results, vital signs
│   │   ├── __init__.py
│   │   ├── models.py
│   │   └── tests/
│   │
│   ├── users/                       # User management & auth
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   └── tests/
│   │
│   └── search/                      # Search history & saved results
│       ├── __init__.py
│       ├── models.py
│       ├── views.py
│       └── tests/
│
├── api/                             # FastAPI layer
│   ├── __init__.py
│   ├── main.py                      # FastAPI app
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── patients.py
│   │   ├── search.py
│   │   └── auth.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── patient.py
│   │   └── search.py
│   └── dependencies.py
│
├── mcp_server/                      # MCP Server for LLM integration
│   ├── __init__.py
│   ├── server.py                    # FastMCP server definition
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── patient_search.py
│   │   ├── cohort_builder.py
│   │   ├── statistics.py
│   │   └── document_retrieval.py
│   └── prompts/
│       └── system_prompts.py
│
├── rag/                             # RAG pipeline
│   ├── __init__.py
│   ├── embeddings.py
│   ├── chunking.py
│   ├── retrieval.py
│   └── context_builder.py
│
├── data_ingestion/                  # Data loading & ETL
│   ├── __init__.py
│   ├── synthea_loader.py            # FHIR/Synthea data loader
│   ├── fhir_parser.py               # FHIR resource parsing
│   ├── nlst_loader.py               # Future: NLST data loader
│   └── external_apis/
│       ├── __init__.py
│       ├── clinicaltrials.py        # ClinicalTrials.gov API
│       └── openfda.py               # OpenFDA API
│
├── frontend/                        # React frontend
│   ├── package.json
│   ├── src/
│   │   ├── App.tsx
│   │   ├── components/
│   │   │   ├── SearchBar.tsx
│   │   │   ├── ResultsList.tsx
│   │   │   ├── PatientDetail.tsx
│   │   │   └── UserProfile.tsx
│   │   ├── pages/
│   │   ├── hooks/
│   │   └── services/
│   └── public/
│
├── tests/                           # ISTQB-aligned test structure
│   ├── __init__.py
│   ├── conftest.py                  # pytest fixtures
│   │
│   ├── unit/                        # Component tests
│   │   ├── test_models.py
│   │   ├── test_fhir_parser.py
│   │   └── test_embeddings.py
│   │
│   ├── integration/                 # Integration tests
│   │   ├── test_data_ingestion.py
│   │   ├── test_api_endpoints.py
│   │   └── test_mcp_tools.py
│   │
│   └── functional/                  # End-to-end tests
│       ├── test_search_workflow.py
│       └── test_user_journey.py
│
├── docs/                            # Documentation
│   ├── data_dictionary.md
│   ├── api_specification.yaml       # OpenAPI spec
│   ├── mcp_tools_reference.md
│   └── deployment_guide.md
│
├── scripts/                         # Utility scripts
│   ├── download_synthea.sh
│   ├── generate_synthea_cohort.sh
│   ├── load_sample_data.py
│   └── create_embeddings.py
│
└── migrations/                      # Django migrations
    └── ...
```

---

## 6. Implementation Phases

### Phase 1: Foundation (Week 1-2)
- [ ] Set up Django project structure
- [ ] Create PostgreSQL database with pgvector
- [ ] Implement core models (Patient, Condition, Observation)
- [ ] Download Synthea lung cancer dataset
- [ ] Build FHIR data ingestion pipeline
- [ ] Unit tests for models and parsers

### Phase 2: API Layer (Week 3)
- [ ] FastAPI gateway setup
- [ ] REST endpoints for patient search
- [ ] User authentication (JWT)
- [ ] Search history tracking
- [ ] Integration tests for API

### Phase 3: MCP Integration (Week 4)
- [ ] FastMCP server with patient search tool
- [ ] Cohort builder tool
- [ ] Statistics tool
- [ ] RAG pipeline with pgvector
- [ ] MCP tool tests

### Phase 4: Frontend (Week 5-6)
- [ ] React frontend scaffold
- [ ] Search interface
- [ ] Results display with ranking
- [ ] Patient detail view
- [ ] User account management
- [ ] Search history display

### Phase 5: Polish & Testing (Week 7-8)
- [ ] End-to-end testing
- [ ] Performance optimization
- [ ] Documentation
- [ ] Security audit

---

## 7. Requirements Traceability (IEC 62304 Alignment)

| Req ID | Category | Requirement | Implementation | Test Case |
|--------|----------|-------------|----------------|-----------|
| REQ-001 | Functional | Gather publicly available EHR data | data_ingestion/synthea_loader.py | test_data_ingestion.py |
| REQ-002 | Functional | Store data in database | apps/patients/models.py | test_models.py |
| REQ-003 | Functional | Allow ancillary data via APIs | data_ingestion/external_apis/ | test_external_apis.py |
| REQ-004 | Functional | MCP access to data | mcp_server/server.py | test_mcp_tools.py |
| REQ-005 | Functional | LLM interpretation of prompts | rag/retrieval.py | test_rag_pipeline.py |
| REQ-006 | Functional | Ranked results with metadata | api/routes/search.py | test_search_ranking.py |
| REQ-007 | Functional | Detailed data view | frontend/PatientDetail.tsx | test_patient_detail.py |
| REQ-008 | Security | Basic user security | apps/users/models.py | test_authentication.py |
| REQ-009 | Functional | Associate searches to user | apps/search/models.py | test_search_history.py |
| REQ-010 | Functional | Retrieve previous results | apps/search/views.py | test_saved_results.py |

---

## 8. Getting Started

```bash
# 1. Clone and setup virtual environment
git clone <repository>
cd lung-cancer-ehr-platform
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Setup PostgreSQL
createdb lung_cancer_ehr
psql lung_cancer_ehr -c "CREATE EXTENSION vector;"

# 4. Configure environment
cp .env.example .env
# Edit .env with your database credentials

# 5. Run migrations
python manage.py migrate

# 6. Download sample Synthea data
./scripts/download_synthea.sh

# 7. Load data
python scripts/load_sample_data.py

# 8. Start development servers
python manage.py runserver  # Django
uvicorn api.main:app --reload  # FastAPI
python mcp_server/server.py  # MCP Server
```

---

## Next Steps

1. **Confirm architecture** - Review this document and provide feedback
2. **Set up local PostgreSQL** - Ensure pgvector extension is available
3. **Download Synthea data** - Start with 1,000 patient sample
4. **Begin Phase 1 implementation** - I'll create the initial codebase

Would you like me to proceed with creating the initial codebase files?
