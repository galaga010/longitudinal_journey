# Longitudinal Journey - Implementation Plan

## Current Status Assessment
✅ Django project structure exists
✅ Basic app structure created (patients, conditions, observations, etc.)
✅ Requirements.txt configured with necessary packages
✅ Project architecture documented
⚠️ Need to fix Django configuration
⚠️ Need to implement data models
⚠️ Need to create MCP server
⚠️ Need to implement data ingestion
⚠️ Need to create frontend

## Phase 1: Fix Django Configuration & Models (Today)

### 1.1 Fix Django Settings
- [ ] Update settings/base.py with proper configuration
- [ ] Configure PostgreSQL connection
- [ ] Add pgvector support
- [ ] Configure CORS for frontend

### 1.2 Create Data Models
- [ ] Patient model with smoking history fields
- [ ] Condition model for diagnoses
- [ ] Observation model for LDCT results
- [ ] Procedure model
- [ ] User and SearchHistory models

### 1.3 Create Migrations
- [ ] Generate initial migrations
- [ ] Add pgvector extension migration

## Phase 2: Data Ingestion Pipeline

### 2.1 Synthea Data Setup
- [ ] Create download script for Synthea data
- [ ] Build FHIR parser for Synthea JSON
- [ ] Create data loader command

### 2.2 External API Integration
- [ ] ClinicalTrials.gov API client
- [ ] OpenFDA API client (for drug data)

## Phase 3: MCP Server Implementation

### 3.1 FastMCP Server Setup
- [ ] Create MCP server with patient search tool
- [ ] Add cohort builder tool
- [ ] Add statistics tool
- [ ] Add document retrieval tool

### 3.2 RAG Pipeline
- [ ] Implement patient data chunking
- [ ] Create embedding generation
- [ ] Setup pgvector search

## Phase 4: FastAPI Gateway

### 4.1 API Endpoints
- [ ] Patient search endpoints
- [ ] Authentication endpoints
- [ ] Search history endpoints
- [ ] Cohort management endpoints

### 4.2 Integration
- [ ] Connect Django models to FastAPI
- [ ] Add JWT authentication
- [ ] Request validation with Pydantic

## Phase 5: Frontend Development

### 5.1 React Setup
- [ ] Create React app with TypeScript
- [ ] Setup routing
- [ ] Configure API client

### 5.2 UI Components
- [ ] Search interface
- [ ] Results display with ranking
- [ ] Patient detail view
- [ ] User account management
- [ ] Search history

## Phase 6: Testing Framework

### 6.1 Unit Tests
- [ ] Model tests
- [ ] Parser tests
- [ ] API tests

### 6.2 Integration Tests
- [ ] Data ingestion tests
- [ ] MCP tool tests
- [ ] End-to-end workflow tests

## Immediate Next Steps (We'll do now):

1. Fix Django configuration
2. Create comprehensive data models
3. Setup Synthea data download script
4. Create basic MCP server
5. Implement initial data loader

Let's start with Step 1!
