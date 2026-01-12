# API Documentation - Lung Cancer EHR Platform

## Overview

The Lung Cancer EHR Platform provides a RESTful API for managing clinical data related to lung cancer research and patient care. The API follows OpenAPI 3.0 specification and uses JWT authentication.

## Base URL

- Development: `http://localhost:8000`
- Production: `https://api.lungcancerehr.com`

## Authentication

The API uses JWT (JSON Web Token) authentication. To access protected endpoints:

1. Obtain a token pair by sending credentials to `/api/token/`
2. Include the access token in the Authorization header: `Bearer <access_token>`
3. Refresh tokens when they expire using `/api/token/refresh/`

### Token Endpoints

#### POST /api/token/
Obtain access and refresh tokens.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

#### POST /api/token/refresh/
Refresh an expired access token.

**Request:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Response:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

## Core Endpoints

### Search Endpoints

#### POST /api/v1/search/patients-simple/
Search for patients with filtering options.

**Headers:**
- `Authorization: Bearer <token>`
- `Content-Type: application/json`

**Request:**
```json
{
  "query": "John Smith",
  "filters": {
    "smoking_status": "current",
    "has_lung_cancer": true,
    "ldct_eligible": true,
    "min_age": 50,
    "max_age": 80,
    "cancer_stage": "IIIA"
  }
}
```

**Response:**
```json
{
  "results": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "full_name": "John Smith",
      "age": 65,
      "smoking_status": "current",
      "pack_years": 40.5,
      "ldct_eligible": true,
      "has_lung_cancer": true,
      "cancer_stage": "IIIA"
    }
  ],
  "count": 1
}
```

#### POST /api/v1/search/chat/
Natural language query interface powered by AI.

**Headers:**
- `Authorization: Bearer <token>`
- `Content-Type: application/json`

**Request:**
```json
{
  "prompt": "Find all patients with stage IIIA lung cancer who are current smokers",
  "context": {
    "include_timeline": true,
    "date_range": {
      "start": "2024-01-01",
      "end": "2024-12-31"
    }
  }
}
```

**Response:**
```json
{
  "answer": "Found 5 patients with stage IIIA lung cancer who are current smokers. These patients have an average age of 67 years and smoking history of 38 pack-years.",
  "data": {
    "patient_count": 5,
    "average_age": 67,
    "average_pack_years": 38
  },
  "confidence": 0.92,
  "sources": [
    {
      "type": "patient",
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "description": "John Smith - Stage IIIA, current smoker"
    }
  ]
}
```

### Patient Endpoints

#### GET /api/v1/patients/
List all patients with optional filtering.

**Query Parameters:**
- `page` (int): Page number (default: 1)
- `page_size` (int): Results per page (default: 20)
- `smoking_status` (string): Filter by smoking status
- `has_lung_cancer` (boolean): Filter cancer patients
- `ldct_eligible` (boolean): Filter LDCT-eligible patients

#### GET /api/v1/patients/{id}/
Get detailed patient information.

#### POST /api/v1/patients/
Create a new patient record.

#### PUT /api/v1/patients/{id}/
Update patient information.

#### DELETE /api/v1/patients/{id}/
Delete a patient record.

#### GET /api/v1/patients/{id}/timeline/
Get chronological timeline of patient events.

**Response:**
```json
{
  "patient_id": "550e8400-e29b-41d4-a716-446655440000",
  "timeline": [
    {
      "date": "2024-03-15",
      "type": "condition",
      "event": "Lung cancer diagnosis",
      "details": {
        "stage": "IIIA",
        "histology": "Adenocarcinoma"
      }
    },
    {
      "date": "2024-02-20",
      "type": "observation",
      "event": "LDCT scan",
      "details": {
        "result": "Suspicious nodule 8mm in RUL",
        "lung_rads": "4A"
      }
    }
  ]
}
```

### Health Check

#### GET /api/health/
Check API status and version.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:00Z",
  "database": "connected",
  "services": {
    "django": "running",
    "mcp_server": "available"
  }
}
```

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "error": "Error message",
  "details": {
    "field": "Additional error information"
  },
  "code": "ERROR_CODE"
}
```

Common HTTP status codes:
- `200 OK`: Success
- `201 Created`: Resource created
- `204 No Content`: Success with no response body
- `400 Bad Request`: Invalid request
- `401 Unauthorized`: Authentication required
- `403 Forbidden`: Access denied
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

## Rate Limiting

API requests are rate-limited to:
- Anonymous users: 100 requests per hour
- Authenticated users: 1000 requests per hour

Rate limit headers are included in responses:
- `X-RateLimit-Limit`: Maximum requests allowed
- `X-RateLimit-Remaining`: Requests remaining
- `X-RateLimit-Reset`: Time when limit resets

## OpenAPI Documentation

Interactive API documentation is available at:
- Swagger UI: `/swagger/`
- ReDoc: `/redoc/`
- OpenAPI JSON: `/api/openapi/`
- OpenAPI YAML: `/swagger.yaml`

## Testing the API

### Using curl

```bash
# Get token
curl -X POST http://localhost:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@example.com", "password": "admin"}'

# Search patients
curl -X POST http://localhost:8000/api/v1/search/patients-simple/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "John", "filters": {"has_lung_cancer": true}}'

# Chat query
curl -X POST http://localhost:8000/api/v1/search/chat/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Find patients eligible for LDCT screening"}'
```

### Using Python

```python
import requests

# Authenticate
response = requests.post('http://localhost:8000/api/token/', json={
    'email': 'admin@example.com',
    'password': 'admin'
})
token = response.json()['access']

# Search patients
headers = {'Authorization': f'Bearer {token}'}
response = requests.post(
    'http://localhost:8000/api/v1/search/patients-simple/',
    headers=headers,
    json={
        'query': 'John',
        'filters': {'has_lung_cancer': True}
    }
)
patients = response.json()['results']
```

### Using the Test Script

```bash
# Run OpenAPI endpoint tests
python test_openapi.py
```

## MCP Server Integration

The MCP (Model Context Protocol) server provides additional AI-powered tools:

- `search_patients`: Advanced patient search
- `build_cohort`: Create research cohorts
- `get_statistics`: Population statistics
- `retrieve_documents`: Clinical documents
- `generate_patient_timeline`: Patient history timeline

MCP server runs on port 8002 and integrates with the main API.

## Best Practices

1. **Always use HTTPS in production**
2. **Store tokens securely** (never in localStorage for web apps)
3. **Implement token refresh** before expiration
4. **Use appropriate HTTP methods** (GET for retrieval, POST for creation, etc.)
5. **Include proper error handling** in client applications
6. **Respect rate limits** to avoid throttling
7. **Use pagination** for large result sets
8. **Cache responses** when appropriate

## Support

For API support:
- Email: support@lungcancerehr.com
- Documentation: https://docs.lungcancerehr.com
- GitHub Issues: https://github.com/your-org/lung-ehr/issues
