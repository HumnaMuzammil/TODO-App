# API Foundation Tasks

**Based on:** api-foundation/plan.md
**Status:** Ready for Implementation
**Total Tasks:** 10

## Task Dependencies

```
TASK-001 (Project Setup)
    │
    ├── TASK-002 (Configuration)
    │       │
    │       ├── TASK-003 (Database Models)
    │       │       │
    │       │       ├── TASK-004 (Auth Service)
    │       │       │       │
    │       │       │       ├── TASK-005 (Auth Endpoints)
    │       │       │       │
    │       │       │       ├── TASK-006 (Rate Limiting)
    │       │       │       │
    │       │       │       ├── TASK-007 (Error Handling)
    │       │       │       │
    │       │       │       ├── TASK-008 (Health Check)
    │       │       │       │
    │       │       │       └── TASK-009 (OpenAPI Config)
    │       │       │
    │       │       └── TASK-010 (CORS & Security)
```

---

## TASK-001: Project Setup

**Feature:** API Foundation
**Spec Reference:** REQ-1 (API Versioning), REQ-2 (Authentication)
**Plan Reference:** Implementation Order Step 1

### Description

Set up the Python project structure with FastAPI, dependencies, and initial configuration.

### Implementation Steps

1. Create `pyproject.toml` with project metadata and dependencies:
   - fastapi ^0.109.0
   - uvicorn ^0.27.0
   - pydantic ^2.5.0
   - python-jose ^3.3.0
   - passlib ^1.7.4
   - python-multipart ^0.0.6
   - sqlmodel ^0.0.14
   - pytest ^7.4.0
   - httpx ^0.26.0

2. Create directory structure:
   ```
   app/
   ├── __init__.py
   ├── main.py
   ├── config.py
   ├── conftest.py
   ├── dependencies.py
   ├── exceptions.py
   ├── middleware/
   ├── models/
   ├── schemas/
   ├── routes/
   ├── services/
   └── repositories/
   ```

3. Create `app/__init__.py` with version constant

4. Create basic `app/main.py` with FastAPI app factory

### Test Cases

- [ ] `test_project_structure()` - Verify all directories exist
- [ ] `test_pyproject_dependencies()` - Verify required packages listed
- [ ] `test_app_imports()` - App imports without errors
- [ ] `test_main_app_created()` - FastAPI app instance created

### Definition of Done

- [ ] pyproject.toml created with all dependencies
- [ ] Directory structure matches plan
- [ ] `uvicorn` can import and run the app
- [ ] All tests pass

---

## TASK-002: Configuration Management

**Feature:** API Foundation
**Spec Reference:** Non-Functional Requirements
**Plan Reference:** Implementation Order Step 2

### Description

Implement configuration management using environment variables and Pydantic settings.

### Implementation Steps

1. Create `app/config.py` with `Settings` class:
   - DATABASE_URL: Neon DB connection string
   - JWT_SECRET_KEY: Secret for JWT signing
   - JWT_ALGORITHM: Default "HS256"
   - ACCESS_TOKEN_EXPIRE_MINUTES: Default 1440 (24h)
   - REFRESH_TOKEN_EXPIRE_DAYS: Default 7
   - OPENAI_API_KEY: Optional, for AI features
   - CORS_ORIGINS: Default "*"
   - ENVIRONMENT: Default "development"

2. Implement `.env.example` file with all required variables

3. Add validation for required secrets (DATABASE_URL, JWT_SECRET_KEY)

4. Implement environment-aware configuration loading

### Test Cases

- [ ] `test_settings_load()` - Settings load from environment
- [ ] `test_required_secrets()` - Validation fails without required secrets
- [ ] `test_default_values()` - Defaults applied correctly
- [ ] `test_env_file_loading()` - .env file loaded in development

### Definition of Done

- [ ] Settings class loads from environment
- [ ] Required variables validated
- [ ] Defaults applied for optional variables
- [ ] .env.example created
- [ ] All tests pass

---

## TASK-003: Database Models

**Feature:** API Foundation
**Spec Reference:** REQ-2 (Authentication)
**Plan Reference:** Implementation Order Step 3

### Description

Create SQLModel entities for User and RefreshToken tables.

### Implementation Steps

1. Create `app/models/user.py`:
   ```python
   class User(SQLModel, table=True):
       id: UUID = Field(default_factory=uuid4, primary_key=True)
       email: str = Field(unique=True, max_length=255)
       hashed_password: str
       is_active: bool = True
       created_at: datetime = Field(default_factory=datetime.utcnow)
       updated_at: datetime = Field(default_factory=datetime.utcnow)
   ```

2. Create `app/models/token.py`:
   ```python
   class RefreshToken(SQLModel, table=True):
       id: UUID = Field(default_factory=uuid4, primary_key=True)
       user_id: UUID = Field(foreign_key="user.id", on_delete=CASCADE)
       token_hash: str = Field(unique=True)
       expires_at: datetime
       created_at: datetime = Field(default_factory=datetime.utcnow)
       revoked_at: datetime | None = None
   ```

3. Create `app/models/__init__.py` exporting models

4. Add indexes as defined in plan (email, user_id, expires_at)

### Test Cases

- [ ] `test_user_model_fields()` - User model has all required fields
- [ ] `test_refresh_token_model()` - RefreshToken model correct
- [ ] `test_user_email_unique()` - Email uniqueness constraint
- [ ] `test_token_user_reference()` - Foreign key to User

### Definition of Done

- [ ] User model created with all fields
- [ ] RefreshToken model created with all fields
- [ ] Foreign key relationships defined
- [ ] Indexes created for queries
- [ ] All tests pass

---

## TASK-004: Authentication Service

**Feature:** API Foundation
**Spec Reference:** REQ-2 (Authentication)
**Plan Reference:** Implementation Order Step 4

### Description

Implement JWT token generation, validation, and password hashing.

### Implementation Steps

1. Create `app/services/auth_service.py`:

   a. Password hashing with bcrypt:
   ```python
   def hash_password(password: str) -> str:
       return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

   def verify_password(password: str, hashed: str) -> bool:
       return bcrypt.checkpw(password.encode(), hashed.encode())
   ```

   b. JWT access token creation:
   ```python
   def create_access_token(user_id: UUID, expires_delta: timedelta) -> str:
       expire = datetime.utcnow() + expires_delta
       payload = {"sub": str(user_id), "exp": expire, "type": "access"}
       return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
   ```

   c. JWT token validation:
   ```python
   def decode_token(token: str) -> UUID | None:
       try:
           payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
           if payload.get("type") != "access":
               return None
           return UUID(payload["sub"])
       except (JWTError, ValueError):
           return None
   ```

   d. Refresh token hash generation:
   ```python
   def create_refresh_token_hash() -> tuple[str, str]:
       token = secrets.token_urlsafe(32)
       hash = hashlib.sha256(token.encode()).hexdigest()
       return token, hash
   ```

2. Implement token verification and user lookup

3. Add token expiration handling

### Test Cases

- [ ] `test_password_hash()` - Password hashing works
- [ ] `test_password_verify()` - Password verification correct
- [ ] `test_password_mismatch()` - Wrong password rejected
- [ ] `test_access_token_create()` - Token creation with user ID
- [ ] `test_access_token_decode()` - Token decode returns user ID
- [ ] `test_expired_token()` - Expired token rejected
- [ ] `test_refresh_token_hash()` - Token hash generation

### Definition of Done

- [ ] Password hashing with bcrypt implemented
- [ ] Access token creation/validation working
- [ ] Refresh token hash generation implemented
- [ ] Token expiration handling works
- [ ] All tests pass (>90% coverage)

---

## TASK-005: Authentication Endpoints

**Feature:** API Foundation
**Spec Reference:** REQ-2 (Authentication)
**Plan Reference:** Implementation Order Step 5

### Description

Implement authentication API endpoints: register, login, refresh, logout, me.

### Implementation Steps

1. Create `app/schemas/request.py`:
   ```python
   class RegisterRequest(BaseModel):
       Email: str = Field(..., max_length=255)
       Password: str = Field(..., min_length=8)

   class LoginRequest(BaseModel):
       Email: str
       Password: str

   class RefreshRequest(BaseModel):
       RefreshToken: str
   ```

2. Create `app/schemas/response.py`:
   ```python
   class TokenResponse(BaseModel):
       AccessToken: str
       RefreshToken: str
       TokenType: str = "Bearer"
       ExpiresIn: int  # seconds

   class UserResponse(BaseModel):
       Id: UUID
       Email: str
       IsActive: bool
       CreatedAt: datetime
   ```

3. Create `app/schemas/error.py`:
   ```python
   class ErrorResponse(BaseModel):
       Error: ErrorDetail
   ```

4. Create `app/routes/auth.py` with endpoints:

   | Method | Path | Function | Description |
   |--------|------|----------|-------------|
   | POST | /api/v1/auth/register | register() | Create new user |
   | POST | /api/v1/auth/login | login() | Obtain tokens |
   | POST | /api/v1/auth/refresh | refresh() | Refresh access token |
   | POST | /api/v1/auth/logout | logout() | Revoke token |
   | GET | /api/v1/auth/me | get_me() | Get current user |

5. Implement user creation with unique email validation

6. Implement login with credential verification

7. Implement refresh token rotation

8. Implement logout with token revocation

### Test Cases

- [ ] `test_register_success()` - User registration works
- [ ] `test_register_duplicate_email()` - Duplicate email rejected (409)
- [ ] `test_register_invalid_password()` - Weak password rejected (422)
- [ ] `test_login_success()` - Login returns tokens
- [ ] `test_login_invalid_credentials()` - Wrong credentials rejected (401)
- [ ] `test_refresh_success()` - Token refresh works
- [ ] `test_refresh_invalid_token()` - Invalid token rejected (401)
- [ ] `test_logout()` - Token revoked
- [ ] `test_get_me()` - Returns current user

### Definition of Done

- [ ] Register endpoint creates user
- [ ] Login endpoint returns tokens
- [ ] Refresh endpoint rotates tokens
- [ ] Logout endpoint revokes token
- [ ] Get me endpoint returns user
- [ ] Error responses follow spec format
- [ ] All tests pass

---

## TASK-006: Rate Limiting Service and Middleware

**Feature:** API Foundation
**Spec Reference:** REQ-6 (Rate Limiting)
**Plan Reference:** Implementation Order Step 6

### Description

Implement rate limiting service and FastAPI middleware.

### Implementation Steps

1. Create `app/services/rate_limit_service.py`:

   ```python
   class RateLimitService:
       def __init__(self, max_requests: int, window_seconds: int):
           self.max_requests = max_requests
           self.window_seconds = window_seconds
           self._storage: dict[str, list[datetime]] = {}

       async def check_limit(self, key: str) -> tuple[bool, int, int]:
           now = datetime.utcnow()
           window_start = now - timedelta(seconds=self.window_seconds)

           # Clean old entries
           self._storage[key] = [t for t in self._storage.get(key, [])
                                  if t > window_start]

           remaining = self.max_requests - len(self._storage[key])

           if len(self._storage[key]) >= self.max_requests:
               reset_time = int((self._storage[key][0] + timedelta(seconds=self.window_seconds)).timestamp())
               return False, 0, reset_time

           self._storage[key].append(now)
           reset_time = int((now + timedelta(seconds=self.window_seconds)).timestamp())
           return True, remaining, reset_time
   ```

2. Create `app/middleware/rate_limit.py`:
   ```python
   @app.middleware("http")
   async def rate_limit_middleware(request: Request, call_next):
       # Skip health check
       if request.url.path == "/health":
           return await call_next(request)

       # Get client identifier
       if request.headers.get("Authorization"):
           user_id = get_current_user_id(request)
           key = f"user:{user_id}"
       else:
           key = f"ip:{request.client.host}"

       # Check limit
       allowed, remaining, reset = await rate_limit_service.check_limit(key)

       # Add headers
       response.headers["X-RateLimit-Limit"] = "1000"
       response.headers["X-RateLimit-Remaining"] = str(remaining)
       response.headers["X-RateLimit-Reset"] = str(reset)

       if not allowed:
           response = JSONResponse(
               status_code=429,
               content={"error": {"code": "rate_limit_exceeded", "message": "Too many requests"}}
           )
           response.headers["Retry-After"] = str(reset - int(datetime.utcnow().timestamp()))
           return response

       return await call_next(request)
   ```

3. Configure rate limits:
   - Authenticated: 1000 requests/hour
   - Unauthenticated: 100 requests/hour
   - Classification: 100 requests/day (handled separately)

### Test Cases

- [ ] `test_rate_limit_counting()` - Request count increments
- [ ] `test_rate_limit_exceeded()` - 429 when limit reached
- [ ] `test_rate_limit_headers()` - Headers added correctly
- [ ] `test_rate_limit_reset()` - Counter resets after window
- [ ] `test_rate_limit_different_users()` - Users tracked separately

### Definition of Done

- [ ] Rate limiting service implemented
- [ ] Middleware applies to all protected endpoints
- [ ] Rate limit headers included in responses
- [ ] 429 response on exceeded limit
- [ ] Retry-After header included
- [ ] All tests pass

---

## TASK-007: Error Handling and Response Formatting

**Feature:** API Foundation
**Spec Reference:** REQ-3 (Request Format), REQ-4 (Response Format), REQ-5 (Error Handling)
**Plan Reference:** Implementation Order Step 7

### Description

Implement consistent error handling and response formatting across the API.

### Implementation Steps

1. Create `app/exceptions.py`:

   ```python
   class AppException(Exception):
       def __init__(self, code: str, message: str, status_code: int = 400):
           self.code = code
           self.message = message
           self.status_code = status_code

   class NotFoundException(AppException):
       def __init__(self, resource: str):
           super().__init__("not_found", f"{resource} not found", 404)

   class UnauthorizedException(AppException):
       def __init__(self, message: str = "Authentication required"):
           super().__init__("authentication_required", message, 401)

   class ForbiddenException(AppException):
       def __init__(self, message: str = "Forbidden"):
           super().__init__("forbidden", message, 403)

   class ValidationException(AppException):
       def __init__(self, details: list):
           super().__init__("validation_error", "Invalid input", 400)
           self.details = details
   ```

2. Create `app/middleware/exception_handler.py`:

   ```python
   @app.exception_handler(AppException)
   async def app_exception_handler(request: Request, exc: AppException):
       return JSONResponse(
           status_code=exc.status_code,
           content={
               "error": {
                   "code": exc.code,
                   "message": exc.message,
                   "request_id": get_request_id(request),
                   "timestamp": datetime.utcnow().isoformat() + "Z"
               }
           }
       )

   @app.exception_handler(RequestValidationError)
   async def validation_exception_handler(request: Request, exc: RequestValidationError):
       errors = [{"field": e["loc"][-1], "message": e["msg"]} for e in exc.errors()]
       # ... format as per spec
   ```

3. Create response wrapper for consistent format:

   ```python
   class ResponseWrapper(BaseModel):
       data: Any | None = None
       meta: dict | None = None
   ```

### Test Cases

- [ ] `test_not_found_response()` - 404 formatted correctly
- [ ] `test_unauthorized_response()` - 401 formatted correctly
- [ ] `test_validation_response()` - 400 with field errors
- [ ] `test_request_id_in_error()` - Request ID included
- [ ] `test_timestamp_in_error()` - UTC timestamp included

### Definition of Done

- [ ] Custom exceptions defined
- [ ] Exception handler registered
- [ ] Error responses follow spec format
- [ ] Request ID in all responses
- [ ] All tests pass

---

## TASK-008: Health Check Endpoint

**Feature:** API Foundation
**Spec Reference:** REQ-7 (Health Check)
**Plan Reference:** Implementation Order Step 8

### Description

Implement health check endpoint with dependency status.

### Implementation Steps

1. Create `app/services/health_service.py`:

   ```python
   class HealthService:
       async def check_database() -> str:
           try:
               # Execute SELECT 1
               return "healthy"
           except Exception:
               return "unhealthy"

       async def check_ai_service() -> str:
           if not OPENAI_API_KEY:
               return "not_configured"
           try:
               # Ping OpenAI
               return "healthy"
           except Exception:
               return "unhealthy"

       async def get_full_health() -> dict:
           return {
               "status": "healthy" if all healthy else "unhealthy",
               "components": {
                   "database": await self.check_database(),
                   "ai_service": await self.check_ai_service()
               }
           }
   ```

2. Create `app/routes/health.py`:

   ```python
   @router.get("/health")
   async def health_check() -> HealthResponse:
       health = await health_service.get_full_health()
       status_code = 200 if health["status"] == "healthy" else 503
       return JSONResponse(content=health, status_code=status_code)
   ```

3. Add version info to health response

### Test Cases

- [ ] `test_health_check_healthy()` - Returns 200 when all healthy
- [ ] `test_health_check_unhealthy()` - Returns 503 when DB unhealthy
- [ ] `test_health_check_components()` - Component statuses included
- [ ] `test_health_check_version()` - Version info included
- [ ] `test_health_check_no_auth()` - No authentication required

### Definition of Done

- [ ] Health endpoint returns 200/503 appropriately
- [ ] Database check implemented
- [ ] AI service check implemented (if configured)
- [ ] Component statuses in response
- [ ] Version information included
- [ ] No authentication required
- [ ] All tests pass

---

## TASK-009: OpenAPI Configuration

**Feature:** API Foundation
**Spec Reference:** OpenAPI Documentation
**Plan Reference:** Implementation Order Step 9

### Description

Configure automatic OpenAPI documentation generation.

### Implementation Steps

1. Update `app/main.py`:

   ```python
   app = FastAPI(
       title="Evolution of Todo API",
       description="AI-powered todo management system",
       version="1.0.0",
       docs_url="/docs",
       redoc_url="/redoc",
       openapi_url="/openapi.json"
   )

   # Add security scheme
   app.openapi_schema["components"]["securitySchemes"] = {
       "Bearer": {
           "type": "http",
           "scheme": "bearer",
           "bearerFormat": "JWT"
       }
   }

   # Apply security globally
   for route in app.routes:
       if hasattr(route, "security"):
           route.security = [{"Bearer": []}]
   ```

2. Configure OpenAPI tags for organization

3. Add examples to request/response schemas

4. Document error responses in each endpoint

### Test Cases

- [ ] `test_openapi_json()` - /openapi.json returns valid schema
- [ ] `test_swagger_ui()` - /docs accessible
- [ ] `test_redoc_ui()` - /redoc accessible
- [ ] `test_security_scheme()` - Bearer auth in schema
- [ ] `test_endpoints_documented()` - All endpoints in schema

### Definition of Done

- [ ] OpenAPI schema at /openapi.json
- [ ] Swagger UI at /docs
- [ ] ReDoc at /redoc
- [ ] Bearer auth security scheme configured
- [ ] Tags organize endpoints
- [ ] All tests pass

---

## TASK-010: CORS and Security Headers

**Feature:** API Foundation
**Spec Reference:** Security Requirements
**Plan Reference:** Implementation Order Step 10

### Description

Configure CORS and security headers for production readiness.

### Implementation Steps

1. Create `app/middleware/cors.py`:

   ```python
   from fastapi.middleware.cors import CORSMiddleware

   origins = config.CORS_ORIGINS.split(",") if config.CORS_ORIGINS != "*" else ["*"]

   app.add_middleware(
       CORSMiddleware,
       allow_origins=origins,
       allow_credentials=True,
       allow_methods=["*"],
       allow_headers=["*"],
   )
   ```

2. Create `app/middleware/security_headers.py`:

   ```python
   @app.middleware("http")
   async def security_headers_middleware(request: Request, call_next):
       response = await call_next(request)
       response.headers["X-Content-Type-Options"] = "nosniff"
       response.headers["X-Frame-Options"] = "DENY"
       response.headers["X-XSS-Protection"] = "1; mode=block"
       response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
       return response
   ```

3. Add request ID middleware:

   ```python
   @app.middleware("http")
   async def request_id_middleware(request: Request, call_next):
       request_id = request.headers.get("X-Request-ID") or str(uuid4())
       response = await call_next(request)
       response.headers["X-Request-ID"] = request_id
       return response
   ```

### Test Cases

- [ ] `test_cors_headers()` - CORS headers present
- [ ] `test_security_headers()` - All security headers present
- [ ] `test_request_id()` - Request ID generated or forwarded
- [ ] `test_options_allow_origin()` - Proper origin handling

### Definition of Done

- [ ] CORS middleware configured
- [ ] Security headers added
- [ ] Request ID tracking implemented
- [ ] All tests pass

---

## Task Summary

| Task | Name | Spec Ref | Status |
|------|------|----------|--------|
| TASK-001 | Project Setup | REQ-1, REQ-2 | Pending |
| TASK-002 | Configuration Management | NFR | Pending |
| TASK-003 | Database Models | REQ-2 | Pending |
| TASK-004 | Authentication Service | REQ-2 | Pending |
| TASK-005 | Authentication Endpoints | REQ-2 | Pending |
| TASK-006 | Rate Limiting | REQ-6 | Pending |
| TASK-007 | Error Handling | REQ-3, REQ-4, REQ-5 | Pending |
| TASK-008 | Health Check | REQ-7 | Pending |
| TASK-009 | OpenAPI Config | OpenAPI | Pending |
| TASK-010 | CORS & Security | Security | Pending |
