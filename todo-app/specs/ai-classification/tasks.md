# AI Classification Tasks

**Based on:** ai-classification/plan.md
**Status:** Ready for Implementation
**Total Tasks:** 11

## Task Dependencies

```
TASK-021 (Classification Models & Schemas)
    │
    ├── TASK-022 (Classifier Interface)
    │       │
    │       ├── TASK-023 (Priority Classifier)
    │       │       │
    │       ├── TASK-024 (Category Classifier)
    │       │       │
    │       ├── TASK-025 (Due Date Classifier)
    │       │       │
    │       ├── TASK-026 (Subtask Classifier)
    │       │       │
    │       └── TASK-027 (Classification Orchestrator)
    │               │
    │               ├── TASK-028 (AI Endpoints)
    │               │       │
    │               └── TASK-029 (Classification Rate Limiting)
    │                       │
    │                       └── TASK-030 (Classification Tests)
    │
    └── TASK-031 (OpenAI Client Interface - Phase III Prep)
```

---

## TASK-021: Classification Models and Schemas

**Feature:** AI Classification
**Spec Reference:** Request/Response Schemas
**Plan Reference:** Implementation Order Step 1

### Description

Create Pydantic models for classification requests, responses, and suggestions.

### Implementation Steps

1. Create `app/schemas/classification_request.py`:

   ```python
   from pydantic import BaseModel, Field
   from typing import Optional
   from uuid import UUID

   class ClassificationRequest(BaseModel):
       Title: str = Field(..., min_length=1, max_length=200)
       Description: Optional[str] = Field(None, max_length=5000)
       SuggestPriority: bool = True
       SuggestCategory: bool = True
       SuggestDueDate: bool = True
       SuggestSubtasks: bool = True
   ```

2. Create `app/schemas/classification_response.py`:

   ```python
   from pydantic import BaseModel, Field
   from typing import Optional, Any, Generic, TypeVar
   from uuid import UUID

   T = TypeVar('T')

   class Suggestion(BaseModel, Generic[T]):
       Value: T
       Confidence: float = Field(..., ge=0.0, le=1.0)
       Source: str = "rule"
       Reasoning: Optional[str] = None

   class CategorySuggestion(BaseModel):
       Category: str
       Confidence: float = Field(..., ge=0.0, le=1.0)

   class ClassificationResponse(BaseModel):
       TaskId: Optional[UUID] = None
       Priority: Optional[Suggestion[TaskPriority]] = None
       Categories: list[CategorySuggestion] = []
       DueDate: Optional[Suggestion[datetime]] = None
       Subtasks: list[str] = []
       RequestId: UUID  # For tracing
   ```

3. Create `app/schemas/classification_batch.py`:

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

4. Update `app/schemas/__init__.py` to export classification schemas

### Test Cases

- [ ] `test_classification_request_validation()` - Valid request accepted
- [ ] `test_classification_request_defaults()` - Default values applied
- [ ] `test_suggestion_confidence_range()` - Confidence 0-1 enforced
- [ ] `test_classification_response_model()` - Response schema correct
- [ ] `test_batch_request_model()` - Batch request schema correct
- [ ] `test_batch_response_model()` - Batch response schema correct

### Definition of Done

- [ ] ClassificationRequest schema created
- [ ] ClassificationResponse schema created
- [ ] Suggestion model with generics
- [ ] CategorySuggestion model created
- [ ] Batch request/response schemas created
- [ ] All field validations match spec
- [ ] All tests pass

---

## TASK-022: Classifier Interface

**Feature:** AI Classification
**Spec Reference:** Architecture
**Plan Reference:** Implementation Order Step 2

### Description

Create base classifier interface and abstract base class.

### Implementation Steps

1. Create `app/services/classification/classifier.py`:

   ```python
   from abc import ABC, abstractmethod
   from typing import TypeVar, Generic

   T = TypeVar('T')

   class Classifier(ABC):
       """Base interface for all classifiers"""

       @abstractmethod
       async def classify(
           self,
           title: str,
           description: str | None = None
       ) -> T:
           """Classify the given text and return a suggestion"""
           pass
   ```

2. Create `app/services/classification/__init__.py`:

   ```python
   from app.services.classification.classifier import Classifier
   from app.services.classification.priority_classifier import PriorityClassifier
   from app.services.classification.category_classifier import CategoryClassifier
   from app.services.classification.due_date_classifier import DueDateClassifier
   from app.services.classification.subtask_classifier import SubtaskClassifier

   __all__ = [
       "Classifier",
       "PriorityClassifier",
       "CategoryClassifier",
       "DueDateClassifier",
       "SubtaskClassifier"
   ]
   ```

### Test Cases

- [ ] `test_classifier_interface_exists()` - Interface defined
- [ ] `test_classifier_subclass_implements()` - Subclasses implement abstract methods

### Definition of Done

- [ ] Classifier base class created
- [ ] Abstract classify method defined
- [ ] TypeVar for generics support
- [ ] All tests pass

---

## TASK-023: Priority Classifier

**Feature:** AI Classification
**Spec Reference:** REQ-1 (Automatic Priority Classification)
**Plan Reference:** Implementation Order Step 3

### Description

Implement rule-based priority classification.

### Implementation Steps

1. Create `app/services/classification/priority_classifier.py`:

   ```python
   from app.services.classification.classifier import Classifier
   from app.schemas.classification_response import Suggestion
   from app.models.task_status import TaskPriority

   class PriorityClassifier(Classifier):
       URGENT_KEYWORDS = [
           "asap", "urgent", "emergency", "critical", "immediately",
           "right now", "as soon as you can", "now!"
       ]

       HIGH_KEYWORDS = [
           "high", "important", "soon", "this week", "priority",
           "crucial", "vital", "essential", "needed"
       ]

       LOW_KEYWORDS = [
           "when possible", "sometime", "low priority", "eventually",
           "when you get a chance", "no rush", "whenever"
       ]

       async def classify(
           self,
           title: str,
           description: str | None = None
       ) -> Suggestion[TaskPriority]:
           text = f"{title} {description or ''}".lower()

           # Check for urgent keywords
           urgent_score = sum(1 for kw in self.URGENT_KEYWORDS if kw in text)
           if urgent_score > 0:
               return Suggestion(
                   Value=TaskPriority.URGENT,
                   Confidence=min(0.95, 0.5 + (urgent_score * 0.15)),
                   Source="rule",
                   Reasoning=f"Found {urgent_score} urgent keyword(s)"
               )

           # Check for high priority keywords
           high_score = sum(1 for kw in self.HIGH_KEYWORDS if kw in text)
           if high_score > 0:
               return Suggestion(
                   Value=TaskPriority.HIGH,
                   Confidence=min(0.85, 0.4 + (high_score * 0.15)),
                   Source="rule",
                   Reasoning=f"Found {high_score} high priority keyword(s)"
               )

           # Check for low priority keywords
           low_score = sum(1 for kw in self.LOW_KEYWORDS if kw in text)
           if low_score > 0:
               return Suggestion(
                   Value=TaskPriority.LOW,
                   Confidence=min(0.80, 0.4 + (low_score * 0.15)),
                   Source="rule",
                   Reasoning=f"Found {low_score} low priority keyword(s)"
               )

           # Default to MEDIUM
           return Suggestion(
               Value=TaskPriority.MEDIUM,
               Confidence=0.6,
               Source="rule",
               Reasoning="No strong indicators, defaulting to MEDIUM"
           )
   ```

### Test Cases

- [ ] `test_priority_urgent_keywords()` - "ASAP" → URGENT
- [ ] `test_priority_emergency()` - "emergency" → URGENT
- [ ] `test_priority_high_keywords()` - "important" → HIGH
- [ ] `test_priority_low_keywords()` - "when possible" → LOW
- [ ] `test_priority_default()` - No keywords → MEDIUM
- [ ] `test_priority_multiple_keywords()` - Mixed keywords handled
- [ ] `test_priority_confidence_urgent()` - Higher confidence for more keywords
- [ ] `test_priority_case_insensitive()` - Case insensitive matching

### Definition of Done

- [ ] PriorityClassifier implements Classifier interface
- [ ] URGENT keywords detected
- [ ] HIGH keywords detected
- [ ] LOW keywords detected
- [ ] Default MEDIUM when no match
- [ ] Confidence scores calculated
- [ ] Reasoning included
- [ ] All tests pass (>90%)

---

## TASK-024: Category Classifier

**Feature:** AI Classification
**Spec Reference:** REQ-2 (Automatic Category Suggestion)
**Plan Reference:** Implementation Order Step 4

### Description

Implement rule-based category classification.

### Implementation Steps

1. Create `app/services/classification/category_classifier.py`:

   ```python
   from app.services.classification.classifier import Classifier
   from app.schemas.classification_response import CategorySuggestion

   class CategoryClassifier(Classifier):
       CATEGORIES = {
           "work": {
               "keywords": [
                   "meeting", "email", "report", "deadline", "project",
                   "presentation", "client", "boss", "colleague", "office",
                   "conference", "schedule", "sync", "follow-up"
               ],
               "weight": 1.0
           },
           "personal": {
               "keywords": [
                   "shopping", "appointment", "family", "health", "exercise",
                   "birthday", "anniversary", "friends", "dinner", "lunch",
                   "breakfast", "grocery", "pharmacy", "doctor", "dentist"
               ],
               "weight": 1.0
           },
           "finance": {
               "keywords": [
                   "bill", "payment", "budget", "invoice", "tax", "bank",
                   "transfer", "expense", "income", "salary", "credit",
                   "debit", "loan", "mortgage", "rent", "insurance"
               ],
               "weight": 1.0
           },
           "learning": {
               "keywords": [
                   "study", "course", "read", "learn", "tutorial",
                   "practice", "homework", "exam", "test", "quiz",
                   "certification", "training", "workshop", "research"
               ],
               "weight": 1.0
           },
           "home": {
               "keywords": [
                   "cleaning", "repair", "maintenance", "organize", "groceries",
                   "laundry", "cooking", "gardening", "yard", "house",
                   "appliance", "furniture", "decorating", "moving", "packing"
               ],
               "weight": 1.0
           }
       }

       MIN_CONFIDENCE = 0.3

       async def classify(
           self,
           title: str,
           description: str | None = None
       ) -> list[CategorySuggestion]:
           text = f"{title} {description or ''}".lower()
           results: list[CategorySuggestion] = []

           for category, config in self.CATEGORIES.items():
               matches = sum(
                   1 for kw in config["keywords"]
                   if kw in text
               )
               if matches > 0:
                   confidence = min(0.95, 0.4 + (matches * 0.15))
                   if confidence >= self.MIN_CONFIDENCE:
                       results.append(CategorySuggestion(
                           Category=category,
                           Confidence=confidence
                       ))

           # Sort by confidence descending
           results.sort(key=lambda x: x.Confidence, reverse=True)

           # Return top 3 categories if multiple matches
           return results[:3]
   ```

### Test Cases

- [ ] `test_category_work()` - "meeting" → work category
- [ ] `test_category_personal()` - "doctor appointment" → personal
- [ ] `test_category_finance()` - "pay bill" → finance
- [ ] `test_category_learning()` - "study course" → learning
- [ ] `test_category_home()` - "clean house" → home
- [ ] `test_category_multiple()` - Multiple categories returned
- [ ] `test_category_no_match()` - Empty list for unknown
- [ ] `test_category_confidence()` - Confidence based on matches
- [ ] `test_category_limit_3()` - Maximum 3 categories returned
- [ ] `test_category_sorting()` - Sorted by confidence

### Definition of Done

- [ ] CategoryClassifier implements Classifier interface
- [ ] All 5 categories detected (work, personal, finance, learning, home)
- [ ] Keywords matched in title and description
- [ ] Confidence scores calculated
- [ ] Results sorted by confidence
- [ ] Maximum 3 categories returned
- [ ] All tests pass (>90%)

---

## TASK-025: Due Date Classifier

**Feature:** AI Classification
**Spec Reference:** REQ-3 (Due Date Estimation)
**Plan Reference:** Implementation Order Step 5

### Description

Implement time expression parsing for due date suggestions.

### Implementation Steps

1. Create `app/services/classification/due_date_classifier.py`:

   ```python
   import re
   from datetime import datetime, timedelta
   from zoneinfo import ZoneInfo
   from app.services.classification.classifier import Classifier
   from app.schemas.classification_response import Suggestion

   class DueDateClassifier(Classifier):
       PATTERNS = [
           (r"tomorrow", "tomorrow"),
           (r"next week", "next_week"),
           (r"in (\d+) days?", "days_from_now"),
           (r"in (\d+) weeks?", "weeks_from_now"),
           (r"by (monday|tuesday|wednesday|thursday|friday|saturday|sunday)", "by_weekday"),
           (r"end of (this week|next week|this month|next month)", "end_of_period"),
           (r"on (\d{1,2})/(\d{1,2})(/(\d{2,4}))?", "specific_date"),
       ]

       async def classify(
           self,
           title: str,
           description: str | None = None
       ) -> Suggestion[datetime] | None:
           text = f"{title} {description or ''}".lower()
           now = datetime.now(ZoneInfo("UTC"))

           # Try to match patterns
           for pattern, pattern_type in self.PATTERNS:
               match = re.search(pattern, text)
               if match:
                   due_date = self._parse_match(pattern_type, match, now)
                   if due_date:
                       confidence = self._calculate_confidence(pattern_type, match)
                       return Suggestion(
                           Value=due_date,
                           Confidence=confidence,
                           Source="rule",
                           Reasoning=f"Detected '{match.group(0)}' time expression"
                       )

           return None

       def _parse_match(
           self,
           pattern_type: str,
           match: re.Match,
           now: datetime
       ) -> datetime | None:
           utc_now = now.astimezone(ZoneInfo("UTC"))

           if pattern_type == "tomorrow":
               return (utc_now + timedelta(days=1)).replace(
                   hour=23, minute=59, second=59, microsecond=0
               )

           elif pattern_type == "next_week":
               days_ahead = 7 - utc_now.weekday()
               if days_ahead <= 0:
                   days_ahead += 7
               return (utc_now + timedelta(days=days_ahead)).replace(
                   hour=23, minute=59, second=59, microsecond=0
               )

           elif pattern_type == "days_from_now":
               days = int(match.group(1))
               return (utc_now + timedelta(days=days)).replace(
                   hour=23, minute=59, second=59, microsecond=0
               )

           elif pattern_type == "weeks_from_now":
               weeks = int(match.group(1))
               return (utc_now + timedelta(weeks=weeks)).replace(
                   hour=23, minute=59, second=59, microsecond=0
               )

           elif pattern_type == "by_weekday":
               weekday_map = {
                   "monday": 0, "tuesday": 1, "wednesday": 2,
                   "thursday": 3, "friday": 4, "saturday": 5, "sunday": 6
               }
               target_weekday = weekday_map[match.group(1).lower()]
               days_ahead = target_weekday - utc_now.weekday()
               if days_ahead < 0 or (days_ahead == 0 and utc_now.hour >= 23):
                   days_ahead += 7
               return (utc_now + timedelta(days=days_ahead)).replace(
                   hour=23, minute=59, second=59, microsecond=0
               )

           elif pattern_type == "end_of_period":
               period = match.group(1).lower()
               if "week" in period:
                   days_until_end = 6 - utc_now.weekday()
                   if days_until_end < 0:
                       days_until_end += 7
                   return (utc_now + timedelta(days=days_until_end)).replace(
                       hour=23, minute=59, second=59, microsecond=0
                   )
               elif "month" in period:
                   if utc_now.month == 12:
                       return utc_now.replace(
                           year=utc_now.year + 1, month=1,
                           day=31, hour=23, minute=59, second=59
                       )
                   else:
                       next_month = utc_now.replace(
                           day=1, hour=0, minute=0, second=0, microsecond=0
                       ) + timedelta(days=32)
                       return (next_month - timedelta(days=1)).replace(
                           hour=23, minute=59, second=59, microsecond=0
                       )

           elif pattern_type == "specific_date":
               month, day = int(match.group(1)), int(match.group(2))
               year = int(match.group(4)) if match.group(4) else utc_now.year
               if match.group(4) is None and (month, day) < (utc_now.month, utc_now.day):
                   year += 1
               try:
                   return datetime(year, month, day, 23, 59, 59,
                                   tzinfo=ZoneInfo("UTC"))
               except ValueError:
                   return None

           return None

       def _calculate_confidence(self, pattern_type: str, match: re.Match) -> float:
           confidence_map = {
               "tomorrow": 0.9,
               "next_week": 0.8,
               "days_from_now": 0.85,
               "weeks_from_now": 0.75,
               "by_weekday": 0.8,
               "end_of_period": 0.7,
               "specific_date": 0.9,
           }
           return confidence_map.get(pattern_type, 0.7)
   ```

### Test Cases

- [ ] `test_due_date_tomorrow()` - "tomorrow" → tomorrow's date
- [ ] `test_due_date_next_week()` - "next week" → next Monday
- [ ] `test_due_date_in_days()` - "in 3 days" → 3 days from now
- [ ] `test_due_date_in_weeks()` - "in 2 weeks" → 2 weeks from now
- [ ] `test_due_date_by_weekday()` - "by Friday" → next Friday
- [ ] `test_due_date_end_of_week()` - "end of week" → Saturday
- [ ] `test_due_date_end_of_month()` - "end of month" → last day
- [ ] `test_due_date_specific()` - "on 3/15" → March 15
- [ ] `test_due_date_no_match()` - No expression → None
- [ ] `test_due_date_invalid_date()` - Invalid date → None
- [ ] `test_due_date_timezone()` - UTC timezone applied
- [ ] `test_due_date_time_set()` - Time set to 23:59:59

### Definition of Done

- [ ] DueDateClassifier implements Classifier interface
- [ ] All time patterns matched (tomorrow, next week, in X days, by weekday, end of, specific date)
- [ ] Due dates in UTC
- [ ] Time set to 23:59:59
- [ ] Invalid dates return None
- [ ] Confidence scores assigned
- [ ] All tests pass (>90%)

---

## TASK-026: Subtask Classifier

**Feature:** AI Classification
**Spec Reference:** REQ-4 (Basic Task Decomposition)
**Plan Reference:** Implementation Order Step 6

### Description

Implement task decomposition for compound tasks.

### Implementation Steps

1. Create `app/services/classification/subtask_classifier.py`:

   ```python
   from app.services.classification.classifier import Classifier

   class SubtaskClassifier(Classifier):
       SEPARATORS = [
           " and ",
           " also ",
           " plus ",
           " as well as ",
           ", and ",
           ", also ",
           " then ",
           "; ",
       ]

       MIN_SUBTASK_LENGTH = 5
       MAX_SUBTASKS = 5

       async def classify(
           self,
           title: str,
           description: str | None = None
       ) -> list[str]:
           text = title.strip()

           # Check if task is complex enough
           if not self._is_complex(text):
               return []

           # Split by separators
           subtasks = self._split(text)

           # Filter and clean
           subtasks = self._filter_and_clean(subtasks)

           # Limit to MAX_SUBTASKS
           return subtasks[:self.MAX_SUBTASKS]

       def _is_complex(self, text: str) -> bool:
           # Check for compound keywords
           for sep in self.SEPARATORS:
               if sep in text.lower():
                   return True

           # Check for length (long tasks might be compound)
           if len(text) >= 50 and "," in text:
               return True

           # Check for multiple verbs (basic heuristic)
           verbs = ["create", "write", "send", "make", "buy", "get", "do", "call", "email"]
           word_count = text.lower().split().count("and")
           return word_count >= 2

       def _split(self, text: str) -> list[str]:
           for sep in self.SEPARATORS:
               if sep in text.lower():
                   return [s.strip() for s in text.split(sep) if s.strip()]

           # If no separator found, return original
           return [text] if text else []

       def _filter_and_clean(self, subtasks: list[str]) -> list[str]:
           cleaned = []
           for task in subtasks:
               # Capitalize first letter
               task = task.strip()
               if task:
                   task = task[0].upper() + task[1:] if len(task) > 1 else task.upper()
                   # Check minimum length
                   if len(task) >= self.MIN_SUBTASK_LENGTH:
                       cleaned.append(task)
           return cleaned
   ```

### Test Cases

- [ ] `test_subtask_compound_and()` - "A and B" → ["A", "B"]
- [ ] `test_subtask_compound_also()` - "A also B" → ["A", "B"]
- [ ] `test_subtask_compound_plus()` - "A plus B" → ["A", "B"]
- [ ] `test_subtask_compound_as_well_as()` - "A as well as B" → ["A", "B"]
- [ ] `test_subtask_single()` - Simple task → []
- [ ] `test_subtask_max_5()` - More than 5 subtasks → first 5
- [ ] `test_subtask_min_length()` - Short subtasks filtered
- [ ] `test_subtask_capitalize()` - First letter capitalized
- [ ] `test_subtask_complex_check()` - Long tasks with commas detected
- [ ] `test_subtask_empty_result()` - Empty list for simple tasks

### Definition of Done

- [ ] SubtaskClassifier implements Classifier interface
- [ ] All separators recognized
- [ ] Compound tasks split correctly
- [ ] Minimum subtask length enforced
- [ ] Maximum 5 subtasks enforced
- [ ] Capitalization applied
- [ ] Simple tasks return empty list
- [ ] All tests pass (>90%)

---

## TASK-027: Classification Orchestrator

**Feature:** AI Classification
**Spec Reference:** Architecture
**Plan Reference:** Implementation Order Step 7

### Description

Create orchestrator that coordinates all classifiers.

### Implementation Steps

1. Create `app/services/classification/orchestrator.py`:

   ```python
   from uuid import uuid4
   from app.schemas.classification_request import ClassificationRequest
   from app.schemas.classification_response import ClassificationResponse

   class ClassificationOrchestrator:
       def __init__(
           self,
           priority_classifier: PriorityClassifier,
           category_classifier: CategoryClassifier,
           due_date_classifier: DueDateClassifier,
           subtask_classifier: SubtaskClassifier
       ):
           self.priority_classifier = priority_classifier
           self.category_classifier = category_classifier
           self.due_date_classifier = due_date_classifier
           self.subtask_classifier = subtask_classifier

       async def classify(
           self,
           request: ClassificationRequest,
           user_id: UUID | None = None
       ) -> ClassificationResponse:
           request_id = uuid4()

           result = ClassificationResponse(RequestId=request_id)

           # Run classifiers based on flags
           if request.SuggestPriority:
               result.Priority = await self.priority_classifier.classify(
                   request.Title, request.Description
               )

           if request.SuggestCategory:
               result.Categories = await self.category_classifier.classify(
                   request.Title, request.Description
               )

           if request.SuggestDueDate:
               result.DueDate = await self.due_date_classifier.classify(
                   request.Title, request.Description
               )

           if request.SuggestSubtasks:
               result.Subtasks = await self.subtask_classifier.classify(
                   request.Title, request.Description
               )

           return result

       async def classify_batch(
           self,
           requests: list[ClassificationRequest],
           user_id: UUID | None = None
       ) -> BatchClassificationResponse:
           results = []
           successful = 0
           failed = 0

           for req in requests:
               try:
                   result = await self.classify(req, user_id)
                   results.append(result)
                   successful += 1
               except Exception:
                   failed += 1
                   results.append(ClassificationResponse(
                       RequestId=uuid4()
                   ))

           return BatchClassificationResponse(
               Results=results,
               Successful=successful,
               Failed=failed,
               Total=len(requests)
           )
   ```

### Test Cases

- [ ] `test_orchestrator_single()` - Single classification works
- [ ] `test_orchestrator_all_flags()` - All classifiers invoked
- [ ] `test_orchestrator_selective_flags()` - Only requested classifiers invoked
- [ ] `test_orchestrator_batch()` - Batch classification works
- [ ] `test_orchestrator_batch_partial()` - Partial success in batch
- [ ] `test_orchestrator_request_id()` - Request ID generated
- [ ] `test_orchestrator_error_handling()` - Errors don't crash batch

### Definition of Done

- [ ] Orchestrator coordinates all classifiers
- [ ] Request flags control which classifiers run
- [ ] RequestId generated for each request
- [ ] Batch processing implemented
- [ ] Error isolation in batch mode
- [ ] All tests pass

---

## TASK-028: AI Endpoints

**Feature:** AI Classification
**Spec Reference:** API Endpoints
**Plan Reference:** Implementation Order Step 8

### Description

Implement AI classification REST endpoints.

### Implementation Steps

1. Create `app/routes/ai.py`:

   ```python
   from fastapi import APIRouter, Depends, HTTPException, status
   from uuid import UUID

   router = APIRouter(prefix="/api/v1/ai", tags=["AI Classification"])

   def get_current_user_id(user: User = Depends(get_current_user)) -> UUID:
       return user.id

   @router.post("/classify")
   async def classify_task(
       request: ClassificationRequest,
       user_id: UUID = Depends(get_current_user_id)
   ) -> ClassificationResponse:
       # Check rate limit
       if not await classification_rate_limit.check_limit(user_id):
           raise HTTPException(
               status_code=status.HTTP_429_TOO_MANY_REQUESTS,
               detail={"code": "rate_limit_exceeded", "message": "Daily classification limit reached"}
           )

       result = await classification_orchestrator.classify(request, user_id)
       await classification_rate_limit.increment(user_id)
       return result

   @router.post("/classify-batch")
   async def classify_batch(
       request: BatchClassificationRequest,
       user_id: UUID = Depends(get_current_user_id)
   ) -> BatchClassificationResponse:
       # Check rate limit (one batch = one classification)
       if not await classification_rate_limit.check_limit(user_id):
           raise HTTPException(
               status_code=status.HTTP_429_TOO_MANY_REQUESTS,
               detail={"code": "rate_limit_exceeded", "message": "Daily classification limit reached"}
           )

       result = await classification_orchestrator.classify_batch(request.Tasks, user_id)
       await classification_rate_limit.increment(user_id)
       return result

   @router.get("/suggestions/{task_id}")
   async def get_suggestions(
       task_id: UUID,
       user_id: UUID = Depends(get_current_user_id)
   ) -> ClassificationResponse:
       # Get task from database
       task = await task_service.get_by_id(task_id, user_id)
       if not task:
           raise HTTPException(
               status_code=status.HTTP_404_NOT_FOUND,
               detail={"code": "not_found", "message": "Task not found"}
           )

       # Classify task
       request = ClassificationRequest(
           Title=task.Title,
           Description=task.Description
       )
       return await classification_orchestrator.classify(request, user_id)
   ```

2. Register router in `app/main.py`

### Test Cases

- [ ] `test_classify_endpoint()` - 200 with classification
- [ ] `test_classify_batch_endpoint()` - 200 with batch results
- [ ] `test_get_suggestions_endpoint()` - 200 with suggestions
- [ ] `test_classify_auth_required()` - 401 without auth
- [ ] `test_classify_rate_limited()` - 429 when limit exceeded
- [ ] `test_get_suggestions_not_found()` - 404 for non-existent task

### Definition of Done

- [ ] POST /ai/classify endpoint working
- [ ] POST /ai/classify-batch endpoint working
- [ ] GET /ai/suggestions/{task_id} endpoint working
- [ ] Rate limiting enforced
- [ ] Authentication required
- [ ] All tests pass

---

## TASK-029: Classification Rate Limiting

**Feature:** AI Classification
**Spec Reference:** Non-Functional (Cost Control)
**Plan Reference:** Implementation Order Step 9

### Description

Implement daily rate limiting for classification requests.

### Implementation Steps

1. Create `app/services/classification_rate_limit_service.py`:

   ```python
   from datetime import datetime, timedelta
   from zoneinfo import ZoneInfo

   class ClassificationRateLimitService:
       MAX_DAILY_CLASSIFICATIONS = 100

       def __init__(self, db_session_factory):
           self.session_factory = db_session_factory

       async def check_limit(self, user_id: UUID) -> tuple[bool, int]:
           """Check if user can make more classifications. Returns (allowed, remaining)"""
           today = datetime.now(ZoneInfo("UTC")).date()
           tomorrow = today + timedelta(days=1)

           async with self.session_factory() as session:
               # Count today's classifications
               result = await session.execute(
                   text("""
                       SELECT COUNT(*) FROM classification_usage
                       WHERE user_id = :user_id
                       AND created_at >= :start_of_day
                       AND created_at < :end_of_day
                   """),
                   {
                       "user_id": user_id,
                       "start_of_day": today,
                       "end_of_day": tomorrow
                   }
               )
               count = result.scalar() or 0

               remaining = self.MAX_DAILY_CLASSIFICATIONS - count
               return remaining > 0, remaining

       async def increment(self, user_id: UUID) -> None:
           """Record a classification usage"""
           today = datetime.now(ZoneInfo("UTC")).date()

           async with self.session_factory() as session:
               await session.execute(
                   text("""
                       INSERT INTO classification_usage (user_id, created_at)
                       VALUES (:user_id, :created_at)
                   """),
                   {
                       "user_id": user_id,
                       "created_at": datetime.now(ZoneInfo("UTC"))
                   }
               )
               await session.commit()
   ```

2. Create database table for tracking:

   ```sql
   CREATE TABLE classification_usage (
       id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
       user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
       created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
   );

   CREATE INDEX idx_classification_usage_user_date ON classification_usage(user_id, created_at);
   ```

3. Add rate limit headers to responses

### Test Cases

- [ ] `test_rate_limit_under()` - Under limit returns True
- [ ] `test_rate_limit_at_limit()` - At limit returns False
- [ ] `test_rate_limit_over()` - Over limit returns False
- [ ] `test_rate_limit_headers()` - Headers added to response
- [ ] `test_rate_limit_increment()` - Usage recorded
- [ ] `test_rate_limit_daily_reset()` - Count resets next day

### Definition of Done

- [ ] Rate limit service implemented
- [ ] 100 requests/day limit enforced
- [ ] Usage recorded in database
- [ ] Daily reset works
- [ ] Rate limit headers included
- [ ] 429 response when exceeded
- [ ] All tests pass

---

## TASK-030: Classification Tests

**Feature:** AI Classification
**Spec Reference:** All requirements
**Plan Reference:** Implementation Order Step 10-11

### Description

Write comprehensive unit and integration tests for classification.

### Implementation Steps

1. Create `tests/test_classification.py` with fixtures

2. Write unit tests for:
   - PriorityClassifier (all keyword patterns)
   - CategoryClassifier (all categories)
   - DueDateClassifier (all date patterns)
   - SubtaskClassifier (all separators)
   - Orchestrator coordination
   - Rate limiting

3. Write integration tests for:
   - Full classification flow
   - Batch classification
   - Rate limiting enforcement
   - Error handling

### Test Coverage Requirements

| Component | Coverage Target |
|-----------|-----------------|
| PriorityClassifier | >90% |
| CategoryClassifier | >90% |
| DueDateClassifier | >90% |
| SubtaskClassifier | >90% |
| Orchestrator | >90% |
| Overall | >85% |

### Test Cases

**Unit Tests:**
- [ ] `test_priority_*` (10+ tests for all patterns)
- [ ] `test_category_*` (10+ tests for all categories)
- [ ] `test_due_date_*` (15+ tests for all patterns)
- [ ] `test_subtask_*` (10+ tests for all separators)
- [ ] `test_orchestrator_*` (5+ tests)
- [ ] `test_rate_limit_service_*` (5+ tests)

**Integration Tests:**
- [ ] `test_classification_flow()`
- [ ] `test_batch_classification()`
- [ ] `test_classification_rate_limit()`
- [ ] `test_classification_endpoints()`
- [ ] `test_classification_error_handling()`

### Definition of Done

- [ ] Unit tests written for all classifiers
- [ ] Integration tests written for endpoints
- [ ] Coverage targets met
- [ ] Tests run successfully in CI
- [ ] All tests pass

---

## TASK-031: OpenAI Client Interface (Phase III Prep)

**Feature:** AI Classification
**Spec Reference:** Architecture
**Plan Reference:** OpenAI Integration (Future)

### Description

Prepare OpenAI client interface for Phase III integration.

### Implementation Steps

1. Create `app/services/ai_client.py`:

   ```python
   from abc import ABC, abstractmethod
   from app.schemas.classification_request import ClassificationRequest
   from app.schemas.classification_response import ClassificationResponse

   class AIClient(ABC):
       """Abstract interface for AI-powered classification"""

       @abstractmethod
       async def classify(
           self,
           request: ClassificationRequest,
           options: ClassificationOptions | None = None
       ) -> ClassificationResponse:
           """Classify using AI model"""
           pass

   class ClassificationOptions(BaseModel):
       """Options for AI classification"""
       Model: str = "gpt-3.5-turbo"
       Temperature: float = 0.3
       MaxTokens: int = 500
       EnablePriority: bool = True
       EnableCategory: bool = True
       EnableDueDate: bool = True
       EnableSubtasks: bool = True

   class OpenAIClient(AIClient):
       """OpenAI implementation of AIClient"""

       def __init__(self, api_key: str):
           self.api_key = api_key
           self.client = openai.AsyncOpenAI(api_key=api_key)

       async def classify(
           self,
           request: ClassificationRequest,
           options: ClassificationOptions | None = None
       ) -> ClassificationResponse:
           # Phase III implementation
           pass
   ```

2. Create classifier interface that allows switching:

   ```python
   class HybridClassifier(Classifier):
       """Classifier that can use rules or AI"""

       def __init__(
           self,
           rule_classifier: Classifier,
           ai_client: AIClient | None = None
       ):
           self.rule_classifier = rule_classifier
           self.ai_client = ai_client

       async def classify(
           self,
           title: str,
           description: str | None = None,
           use_ai: bool = False
       ) -> Suggestion:
           if use_ai and self.ai_client:
               # Use AI
               pass
           else:
               # Use rules
               return await self.rule_classifier.classify(title, description)
   ```

### Test Cases

- [ ] `test_ai_client_interface_exists()` - Interface defined
- [ ] `test_classification_options_defaults()` - Default options correct
- [ ] `test_hybrid_classifier_switch()` - Can switch between rule and AI

### Definition of Done

- [ ] AIClient abstract interface defined
- [ ] ClassificationOptions defined
- [ ] OpenAIClient placeholder created
- [ ] HybridClassifier for switching
- [ ] Ready for Phase III implementation
- [ ] All tests pass

---

## Task Summary

| Task | Name | Spec Ref | Status |
|------|------|----------|--------|
| TASK-021 | Classification Models & Schemas | Request/Response | Pending |
| TASK-022 | Classifier Interface | Architecture | Pending |
| TASK-023 | Priority Classifier | REQ-1 | Pending |
| TASK-024 | Category Classifier | REQ-2 | Pending |
| TASK-025 | Due Date Classifier | REQ-3 | Pending |
| TASK-026 | Subtask Classifier | REQ-4 | Pending |
| TASK-027 | Classification Orchestrator | Architecture | Pending |
| TASK-028 | AI Endpoints | API Endpoints | Pending |
| TASK-029 | Classification Rate Limiting | Cost Control | Pending |
| TASK-030 | Classification Tests | All | Pending |
| TASK-031 | OpenAI Client Interface | Future | Pending |
