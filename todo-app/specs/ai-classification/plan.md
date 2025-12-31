# AI Classification Implementation Plan

**Based on:** ai-classification/spec.md
**Status:** Draft
**Version:** 1.0

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     AI Routes (FastAPI)                     │
├─────────────────────────────────────────────────────────────┤
│  AIController                                               │
│  ├── POST /ai/classify        → classify_single()          │
│  ├── POST /ai/classify-batch  → classify_batch()           │
│  └── GET /ai/suggestions/{id} → get_suggestions()          │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   Classification Services                   │
├─────────────────────────────────────────────────────────────┤
│  ClassificationOrchestrator                                 │
│  └── Coordinates classification pipeline                    │
├─────────────────────────────────────────────────────────────┤
│  Specific Classifiers (Chain of Responsibility)             │
│  ├── PriorityClassifier    → Rule-based priority detection │
│  ├── CategoryClassifier    → Rule-based category detection │
│  ├── DueDateClassifier     → Time expression parsing       │
│  └── SubtaskClassifier     → Task decomposition            │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    OpenAI Integration (Future)              │
├─────────────────────────────────────────────────────────────┤
│  OpenAIClient                → AI-powered classification   │
│  (Prepared for Phase III, not used in Phase I)             │
└─────────────────────────────────────────────────────────────┘
```

## Key Decisions

### DEC-1: Rule-Based Classification for Phase I

**Options Considered:**
- Full OpenAI integration
- Rule-based keyword matching
- Hybrid approach (rule + AI)

**Decision:** Rule-based for Phase I

**Rationale:**
- Specification allows rule-based fallback
- Faster response times (<500ms requirement)
- No API cost for classification
- OpenAI integration prepared for Phase III
- Sufficient accuracy for basic keyword detection

### DEC-2: Classification Request Flow

**Options Considered:**
- Synchronous classification on every task create
- Asynchronous background classification
- On-demand classification via API

**Decision:** On-demand synchronous with optional auto-classify

**Rationale:**
- Specification defines `/ai/classify` endpoint (explicit)
- Task creation returns immediately
- Classification can be triggered separately
- Batch endpoint for bulk classification
- Daily limit enforcement (100/day)

### DEC-3: Chain of Responsibility Pattern

**Options Considered:**
- Monolithic classification function
- Separate classifiers with orchestration

**Decision:** Chain of Responsibility

**Rationale:**
- Each classifier is independent
- Easy to add/remove classifiers
- Each classifier handles one classification type
- Easy to test each classifier in isolation
- Clear interface for future AI classifiers

## Project Structure Addition

```
app/
├── models/
│   └── classification.py    # Classification suggestion models
├── schemas/
│   ├── classification_request.py
│   └── classification_response.py
├── services/
│   ├── classification/
│   │   ├── __init__.py
│   │   ├── classifier.py              # Base interface
│   │   ├── orchestrator.py            # Classification pipeline
│   │   ├── priority_classifier.py     # Priority detection
│   │   ├── category_classifier.py     # Category detection
│   │   ├── due_date_classifier.py     # Time parsing
│   │   └── subtask_classifier.py      # Task decomposition
│   └── ai_client.py                   # OpenAI client (Phase III prep)
└── routes/
    └── ai.py                          # AI endpoints
```

## Implementation Order

1. **Step 1:** Define classification schemas and models
2. **Step 2:** Create base classifier interface
3. **Step 3:** Implement PriorityClassifier (keyword matching)
4. **Step 4:** Implement CategoryClassifier (keyword matching)
5. **Step 5:** Implement DueDateClassifier (date parsing)
6. **Step 6:** Implement SubtaskClassifier (sentence splitting)
7. **Step 7:** Create ClassificationOrchestrator
8. **Step 8:** Implement AI endpoints
9. **Step 9:** Add rate limiting (100/day)
10. **Step 10:** Write unit tests
11. **Step 11:** Write integration tests

## Classification Schemas

### Suggestion Model

```python
class Suggestion(BaseModel):
    Value: Any           # Suggested value
    Confidence: float    # 0.0 to 1.0
    Source: str = "rule"  # "rule" or "ai" (future)
    Reasoning: Optional[str] = None

class CategorySuggestion(BaseModel):
    Category: str
    Confidence: float
```

### Classification Request

```python
class ClassificationRequest(BaseModel):
    Title: str = Field(..., min_length=1, max_length=200)
    Description: Optional[str] = Field(None, max_length=5000)
    SuggestPriority: bool = True
    SuggestCategory: bool = True
    SuggestDueDate: bool = True
    SuggestSubtasks: bool = True
```

### Classification Response

```python
class ClassificationResponse(BaseModel):
    TaskId: Optional[UUID] = None  # None if no task created yet
    Priority: Optional[Suggestion[TaskPriority]] = None
    Categories: list[CategorySuggestion] = []
    DueDate: Optional[Suggestion[datetime]] = None
    Subtasks: list[str] = []
    RequestId: UUID  # For tracing
```

### Batch Classification

```python
class BatchClassificationRequest(BaseModel):
    Tasks: list[ClassificationRequest]
    SuggestPriority: bool = True
    SuggestCategory: bool = True
    SuggestDueDate: bool = True
    SuggestSubtasks: bool = True

class BatchClassificationResponse(BaseModel):
    Results: list[ClassificationResponse]
    Successful: int
    Failed: int
    Total: int
```

## Classifier Implementations

### PriorityClassifier

```python
class PriorityClassifier:
    URGENT_KEYWORDS = ["asap", "urgent", "emergency", "critical", "immediately"]
    HIGH_KEYWORDS = ["high", "important", "soon", "this week", "priority"]
    LOW_KEYWORDS = ["when possible", "sometime", "low priority", "eventually"]

    def classify(title: str, description: str | None) -> Suggestion[TaskPriority]:
        # Keyword matching with scoring
        # Returns highest matching priority with confidence score
```

### CategoryClassifier

```python
class CategoryClassifier:
    CATEGORIES = {
        "work": ["meeting", "email", "report", "deadline", "project", "presentation"],
        "personal": ["shopping", "appointment", "family", "health", "exercise"],
        "finance": ["bill", "payment", "budget", "invoice", "tax"],
        "learning": ["study", "course", "read", "learn", "tutorial", "practice"],
        "home": ["cleaning", "repair", "maintenance", "organize", "groceries"],
    }

    def classify(title: str, description: str | None) -> list[CategorySuggestion]:
        # Match keywords, calculate confidence
        # Return sorted by confidence
```

### DueDateClassifier

```python
class DueDateClassifier:
    PATTERNS = [
        (r"tomorrow", "tomorrow"),
        (r"next week", "next_week"),
        (r"in (\d+) days", "days_from_now"),
        (r"by (\w+day)", "next_weekday"),
        (r"end of (month|week)", "end_of_period"),
    ]

    def classify(title: str, description: str | None) -> Suggestion[datetime] | None:
        # Parse time expressions
        # Convert to UTC datetime
        # Return None if no pattern matched
```

### SubtaskClassifier

```python
class SubtaskClassifier:
    SEPARATORS = [" and ", " also ", " plus ", " as well as ", ", and ", ", also "]

    def classify(title: str, description: str | None) -> list[str]:
        # Split on compound separators
        # Filter short/empty results
        # Limit to 5 subtasks max
        # Return list of subtask titles
```

## Rate Limiting

### Daily Limit Service

```python
class ClassificationRateLimitService:
    MAX_DAILY_CLASSIFICATIONS = 100

    async def check_limit(user_id: UUID) -> tuple[bool, int]:
        # Check Redis or database for today's count
        # Return (is_allowed, remaining)

    async def increment(user_id: UUID):
        # Increment count for today
        # Set expiry to midnight UTC
```

### Rate Limit Headers

```python
# Response headers for classification endpoints
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 85
X-RateLimit-Reset: 1704067200  # Unix timestamp for midnight UTC
```

## Testing Strategy

### Unit Tests

| Component | Test Cases |
|-----------|------------|
| PriorityClassifier | All urgency levels, mixed keywords, no match |
| CategoryClassifier | All categories, multiple matches, no match |
| DueDateClassifier | All time patterns, invalid patterns, edge dates |
| SubtaskClassifier | Single task, compound tasks, max 5 limit |
| RateLimitService | Daily reset, counting, enforcement |

### Integration Tests

| Scenario | Expected Result |
|----------|-----------------|
| Classify simple task | Correct priority, category, no due date |
| Classify urgent task | URGENT priority detected |
| Classify "buy groceries and clean kitchen" | 2 subtasks generated |
| Classify "finish report next week" | Due date ~1 week out |
| Exceed daily limit (101st) | 429 response |
| Batch classify 10 tasks | All classified within 3s |

### Test Coverage Target
- Unit: >90%
- Integration: >80%
- Overall: >85%

## Performance Targets

| Operation | Target |
|-----------|--------|
| Single classification | < 500ms p95 |
| Batch classification (10) | < 3s p95 |
| Rate limit check | < 10ms |
| All classifiers combined | < 300ms typical |

## Fallback Strategy

If classification service fails:
1. Return empty suggestions (all None/[])
2. Log error with request_id
3. Don't block task creation
4. User can retry classification later

## OpenAI Integration (Phase III Prep)

```python
# Interface prepared for Phase III
class OpenAIClient:
    async def classify(
        title: str,
        description: str | None,
        options: ClassificationOptions
    ) -> ClassificationResponse:
        """Full AI-powered classification"""
```

The `classifier.py` interface should allow easy swapping:
```python
class Classifier(ABC):
    @abstractmethod
    def classify(self, title: str, description: str | None) -> Suggestion:
        pass
```

## Risk Analysis

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Poor classification accuracy | Medium | Medium | Improve rule set, add AI in Phase III |
| Rate limit bypass | Low | Low | Multiple tracking strategies |
| Date parsing errors | Low | Medium | Default to None, never guess wrong |
| Subtask explosion | Low | Low | Hard limit of 5 |

## Definition of Done

- [ ] All classification types implemented (priority, category, due date, subtasks)
- [ ] Single and batch classification endpoints work
- [ ] Rate limiting enforces 100/day limit
- [ ] Response times within SLA (<500ms single, <3s batch)
- [ ] Fallback behavior works (empty suggestions on error)
- [ ] Unit tests pass with >90% coverage
- [ ] Integration tests pass
- [ ] OpenAPI documentation complete
- [ ] OpenAI client interface ready for Phase III
