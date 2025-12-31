# API Foundation Specification

**Feature:** RESTful API Foundation
**Phase:** I - Foundation
**Status:** Draft
**Version:** 1.0

## Overview

This specification defines the foundational API layer for the Evolution of Todo system. All API endpoints follow RESTful principles with consistent patterns for authentication, versioning, error handling, and response formats.

## Functional Requirements

### REQ-1: API Versioning

**Given** the system supports multiple API versions
**When** clients make requests
**Then** the API uses URL-based versioning

**Versioning Scheme:**
- Major version in URL path: `/api/v1/...`
- Breaking changes require version increment
- Non-breaking additions can occur within version

**Acceptance Criteria:**
- [ ] All endpoints under `/api/v1/` prefix
- [ ] Version header also accepted (`Accept: application/vnd.todo.v1+json`)
- [ ] Deprecation warnings in response headers for deprecated endpoints
- [ ] Version information included in health check response

### REQ-2: Authentication

**Given** users must authenticate to access the API
**When** users make requests
**Then** the API requires Bearer token authentication

**Authentication Flow:**
- Token obtained via login endpoint
- Token included in Authorization header: `Bearer <token>`
- Token expires after configurable duration (default: 24 hours)

**Acceptance Criteria:**
- [ ] Unauthenticated requests receive 401 response
- [ ] Invalid tokens receive 401 response
- [ ] Expired tokens receive 401 response
- [ ] Token refresh endpoint available

### REQ-3: Request Format

**Given** clients send requests to the API
**When** requests have bodies
**Then** the API uses JSON format with consistent structure

**Content-Type:** `application/json`

**Request Body Requirements:**
- PascalCase for field names
- No extra fields beyond schema
- Required fields explicitly documented

**Acceptance Criteria:**
- [ ] Content-Type validation for POST/PUT/PATCH
- [ ] JSON parsing errors return 400 with details
- [ ] Unknown fields ignored with warning log
- [ ] Request size limit enforced (1MB max)

### REQ-4: Response Format

**Given** the API processes requests
**When** responses are returned
**Then** responses follow consistent format

**Success Response Structure:**

```json
{
  "data": { ... },  // Response payload
  "meta": {         // Optional pagination/info
    "page": 1,
    "page_size": 20,
    "total": 100
  }
}
```

**Single Item Response:**
```json
{
  "data": {
    "id": "uuid",
    "title": "Task title",
    ...
  }
}
```

**List Response:**
```json
{
  "data": [
    { "id": "uuid", "title": "Task 1", ... },
    { "id": "uuid", "title": "Task 2", ... }
  ],
  "meta": {
    "page": 1,
    "page_size": 20,
    "total": 50,
    "total_pages": 3
  }
}
```

**Acceptance Criteria:**
- [ ] Consistent response structure across all endpoints
- [ ] PascalCase field naming in responses
- [ ] UTC timestamps in ISO 8601 format
- [ ] Empty lists returned as `[]`, not null

### REQ-5: Error Handling

**Given** the API encounters errors
**When** errors occur
**Then** responses include consistent error format

**Error Response Structure:**

```json
{
  "error": {
    "code": "error_type",
    "message": "Human-readable description",
    "details": [ ... ],  // Optional field-specific errors
    "request_id": "uuid",
    "timestamp": "2024-01-01T00:00:00Z"
  }
}
```

**Error Codes:**

| Code | HTTP Status | Description |
|------|-------------|-------------|
| validation_error | 400 | Invalid input data |
| authentication_required | 401 | No or invalid token |
| forbidden | 403 | Valid token, insufficient permissions |
| not_found | 404 | Resource not found |
| rate_limit_exceeded | 429 | Too many requests |
| internal_error | 500 | Server error |
| service_unavailable | 503 | Temporary service issue |

**Acceptance Criteria:**
- [ ] Error responses follow defined structure
- [ ] Stack traces never exposed to clients
- [ ] Request ID included for tracing
- [ ] Rate limit headers included when applicable

### REQ-6: Rate Limiting

**Given** the API protects against abuse
**When** clients exceed limits
**Then** the API enforces rate limits

**Rate Limits (Phase I):**
- Authenticated users: 1000 requests/hour
- Unauthenticated: 100 requests/hour
- AI classification: 100 requests/day

**Rate Limit Headers:**

| Header | Description |
|--------|-------------|
| X-RateLimit-Limit | Maximum requests per window |
| X-RateLimit-Remaining | Requests remaining in window |
| X-RateLimit-Reset | Unix timestamp when window resets |

**Acceptance Criteria:**
- [ ] Rate limits enforced per user
- [ ] 429 response when limit exceeded
- [ ] Retry-After header included in 429 responses
- [ ] Rate limits configurable per endpoint

### REQ-7: Health Check

**Given** monitoring systems need health status
**When** health check endpoint is queried
**Then** the API returns system status

**Endpoint:** `GET /health`

**Response (200):**

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "components": {
    "database": "healthy",
    "ai_service": "healthy"
  },
  "timestamp": "2024-01-01T00:00:00Z"
}
```

**Response (503):**

```json
{
  "status": "unhealthy",
  "version": "1.0.0",
  "components": {
    "database": "unhealthy",
    "ai_service": "healthy"
  },
  "issues": ["database_connection_failed"],
  "timestamp": "2024-01-01T00:00:00Z"
}
```

**Acceptance Criteria:**
- [ ] Health endpoint requires no authentication
- [ ] Response includes all component statuses
- [ ] Response time < 100ms
- [ ] Detailed status for each dependency

## API Endpoints Summary

### Authentication

| Method | Path | Description |
|--------|------|-------------|
| POST | /api/v1/auth/register | Register new user |
| POST | /api/v1/auth/login | Obtain access token |
| POST | /api/v1/auth/refresh | Refresh access token |
| POST | /api/v1/auth/logout | Revoke token |
| GET | /api/v1/auth/me | Get current user info |

### Tasks

| Method | Path | Description |
|--------|------|-------------|
| POST | /api/v1/tasks | Create task |
| GET | /api/v1/tasks | List tasks |
| GET | /api/v1/tasks/{id} | Get task |
| PUT | /api/v1/tasks/{id} | Update task |
| DELETE | /api/v1/tasks/{id} | Delete task |

### AI Classification

| Method | Path | Description |
|--------|------|-------------|
| POST | /api/v1/ai/classify | Classify task |
| POST | /api/v1/ai/classify-batch | Batch classify |
| GET | /api/v1/ai/suggestions/{task_id} | Get suggestions |

### System

| Method | Path | Description |
|--------|------|-------------|
| GET | /health | Health check |
| GET | /api/v1/info | API information |

## OpenAPI Documentation

**Given** API consumers need documentation
**When** documentation is accessed
**Then** OpenAPI 3.0 specification is available

**Endpoint:** `GET /openapi.json`

**Acceptance Criteria:**
- [ ] OpenAPI spec at /openapi.json
- [ ] Swagger UI at /docs
- [ ] ReDoc at /redoc
- [ ] Spec includes all endpoints, schemas, examples
- [ ] Spec updated with each deployment

## Non-Functional Requirements

### Performance
- API response time: < 100ms p95 (excluding AI classification)
- Health check: < 50ms p95
- Concurrent connections: 1000+

### Security
- HTTPS required in production
- CORS configured for authorized origins
- Input validation on all endpoints
- No sensitive data in logs

### Reliability
- 99.9% availability target
- Graceful degradation
- Circuit breaker for dependencies
