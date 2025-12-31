# API Foundation Implementation Plan

**Based on:** api-foundation/spec.md
**Status:** Draft
**Version:** 1.0

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     FastAPI Application                      │
├─────────────────────────────────────────────────────────────┤
│  Middleware Layer                                           │
│  ├── Authentication (JWT Bearer)                            │
│  ├── Rate Limiting                                          │
│  ├── Request ID Logging                                     │
│  ├── CORS                                                   │
│  └── Exception Handling                                     │
├─────────────────────────────────────────────────────────────┤
│  API Routes                                                 │
│  ├── /auth/* (AuthController)                               │
│  ├── /tasks/* (TaskController)                              │
│  ├── /ai/* (AIController)                                   │
│  ├── /health (HealthController)                             │
│  └── /openapi.json (OpenAPI)                                │
├─────────────────────────────────────────────────────────────┤
│  Services Layer                                             │
│  ├── AuthService                                            │
│  ├── RateLimitService                                       │
│  └── HealthService                                          │
├─────────────────────────────────────────────────────────────┤
│  Repository Layer                                           │
│  └── UserRepository                                         │
└─────────────────────────────────────────────────────────────┘
```

## Key Decisions

### DEC-1: FastAPI as Foundation Framework

**Options Considered:**
- Flask with extensions
- Django REST Framework
- Aiohttp

**Decision:** FastAPI

**Rationale:**
- Native async support aligns with future Phase IV requirements
- Automatic OpenAPI documentation generation
- Pydantic validation built-in
- Type safety with Python 3.11+
- High performance (comparable to Node.js/Go)

### DEC-2: JWT for Authentication

**Options Considered:**
- Session-based auth
- OAuth2 with opaque tokens
- JWT (JSON Web Tokens)

**Decision:** JWT with refresh tokens

**Rationale:**
- Stateless server design
- Scales horizontally
- Refresh token rotation for security
- Industry standard for APIs

### DEC-3: In-Memory Rate Limiting (Phase I)

**Options Considered:**
- Redis-based distributed rate limiting
- In-memory dictionary with TTL

**Decision:** In-memory for Phase I

**Rationale:**
- Simpler deployment for Phase I
- Redis adds infrastructure complexity
- Can upgrade to Redis in later phases
- User limit of 1000 req/hour is well within single-node capacity

## Project Structure

```
app/
├── __init__.py
├── main.py                    # FastAPI application factory
├── config.py                  # Configuration management
├── conftest.py                # Pytest fixtures
├── dependencies.py            # FastAPI dependencies
├── exceptions.py              # Custom exceptions
├── middleware/
│   ├── __init__.py
│   ├── auth.py                # JWT authentication middleware
│   ├── rate_limit.py          # Rate limiting middleware
│   ├── request_id.py          # Request ID generation
│   └── cors.py                # CORS configuration
├── models/
│   ├── __init__.py
│   ├── user.py                # User model
│   └── token.py               # Token models
├── schemas/
│   ├── __init__.py
│   ├── request.py             # Request DTOs
│   ├── response.py            # Response DTOs
│   └── error.py               # Error response DTOs
├── routes/
│   ├── __init__.py
│   ├── auth.py                # Authentication endpoints
│   ├── tasks.py               # Task endpoints (stub)
│   ├── ai.py                  # AI endpoints (stub)
│   ├── health.py              # Health check
│   └── openapi.py             # OpenAPI configuration
├── services/
│   ├── __init__.py
│   ├── auth_service.py        # JWT token generation/validation
│   ├── rate_limit_service.py  # Rate limit tracking
│   └── health_service.py      # Health check aggregation
└── repositories/
    ├── __init__.py
    └── user_repository.py     # User data access
```

## Implementation Order

1. **Step 1:** Project setup (pyproject.toml, directory structure)
2. **Step 2:** Configuration and environment handling
3. **Step 3:** Database models (SQLModel User, Token)
4. **Step 4:** Authentication service (JWT)
5. **Step 5:** Authentication endpoints
6. **Step 6:** Rate limiting service and middleware
7. **Step 7:** Error handling and response formatting
8. **Step 8:** Health check endpoint
9. **Step 9:** OpenAPI configuration
10. **Step 10:** CORS and security headers

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| fastapi | ^0.109.0 | API framework |
| uvicorn | ^0.27.0 | ASGI server |
| pydantic | ^2.5.0 | Validation |
| python-jose | ^3.3.0 | JWT handling |
| passlib | ^1.7.4 | Password hashing |
| python-multipart | ^0.0.6 | Form parsing |

## Database Schema

### User Table (PostgreSQL via SQLModel)

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
```

### Refresh Token Table

```sql
CREATE TABLE refresh_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    revoked_at TIMESTAMP NULL
);

CREATE INDEX idx_refresh_tokens_user_id ON refresh_tokens(user_id);
CREATE INDEX idx_refresh_tokens_expires ON refresh_tokens(expires_at);
```

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| DATABASE_URL | Yes | - | Neon DB connection string |
| JWT_SECRET_KEY | Yes | - | Secret for JWT signing |
| JWT_ALGORITHM | No | HS256 | JWT algorithm |
| ACCESS_TOKEN_EXPIRE_MINUTES | No | 1440 | Token lifetime (24h) |
| REFRESH_TOKEN_EXPIRE_DAYS | No | 7 | Refresh token lifetime |
| OPENAI_API_KEY | No | - | OpenAI API key (for AI features) |
| CORS_ORIGINS | No | * | Comma-separated allowed origins |

## Testing Strategy

### Unit Tests
- AuthService: token generation, validation, password hashing
- RateLimitService: limit tracking, window expiration
- Request/Response schemas: validation edge cases
- Middleware: header injection, authentication flow

### Integration Tests
- Full auth flow: register → login → refresh → logout
- Rate limit enforcement
- Error response formatting
- Health check dependency checking

### Test Coverage Target
- Unit: >90%
- Integration: >80%
- Overall: >85%

## Security Considerations

1. **Password Hashing:** bcrypt via passlib
2. **Token Security:** RS256 for production (or HS256 with strong secret)
3. **Rate Limiting:** Prevent brute force attacks
4. **Input Validation:** Pydantic models for all inputs
5. **Error Messages:** No sensitive data leakage
6. **CORS:** Strict origin validation
7. **HTTPS:** Enforce in production (headers)

## Deployment Notes

### Docker (Phase I)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml .
RUN pip install -r pyproject.toml
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Health Check Dependencies

| Component | Check Method |
|-----------|--------------|
| Database | SELECT 1 query |
| AI Service | Ping endpoint (if configured) |

## Risk Analysis

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| JWT secret leakage | Critical | Low | Rotate regularly, use secrets manager |
| Database connection failure | High | Medium | Retry logic, circuit breaker |
| Rate limit bypass | Medium | Low | Multiple tracking strategies |
| Token replay | Medium | Low | Token binding, short expiration |

## Definition of Done

- [ ] All endpoints return consistent response format
- [ ] Authentication flow tested (register, login, refresh, logout)
- [ ] Rate limiting enforced correctly
- [ ] Health check reports all dependencies
- [ ] OpenAPI documentation generated and accessible
- [ ] Unit tests pass with >85% coverage
- [ ] Integration tests pass
- [ ] Docker image builds successfully
- [ ] Security review completed
