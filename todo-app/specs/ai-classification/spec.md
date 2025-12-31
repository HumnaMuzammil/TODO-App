# AI Classification Specification

**Feature:** AI-Powered Task Classification
**Phase:** I - Foundation
**Status:** Draft
**Version:** 1.0

## Overview

This specification defines the AI-powered task classification functionality. When users create tasks, the system analyzes the task title (and optionally description) to automatically suggest:
- Priority level
- Category
- Due date estimate
- Sub-tasks decomposition (basic)

## Functional Requirements

### REQ-1: Automatic Priority Classification

**Given** a user creates a new task
**When** the task title contains urgency indicators
**Then** the system analyzes natural language cues and suggests an appropriate priority level

**Priority Detection Heuristics:**
- "ASAP", "urgent", "emergency", "critical", "immediately" → URGENT
- "high", "important", "soon", "this week" → HIGH
- "when possible", "sometime", "low priority" → LOW
- Default: MEDIUM (if no strong indicators)

**Acceptance Criteria:**
- [ ] Priority suggestion appears in task response
- [ ] Suggestion is clearly marked as AI-generated
- [ ] User can override the suggestion
- [ ] Original priority not modified without user confirmation

### REQ-2: Automatic Category Suggestion

**Given** a user creates a new task
**When** the task title or description is provided
**Then** the system analyzes the content and suggests one or more categories

**Category Detection:**
- Work-related keywords: meeting, email, report, deadline, project, presentation
- Personal-related keywords: shopping, appointment, family, health, exercise
- Finance-related keywords: bill, payment, budget, invoice, tax
- Learning-related keywords: study, course, read, learn, tutorial, practice
- Home-related keywords: cleaning, repair, maintenance, organize, groceries

**Acceptance Criteria:**
- [ ] At least one category suggested when content is analyzable
- [ ] Suggestions include confidence scores (0.0-1.0)
- [ ] Suggestions are distinct from user-defined categories
- [ ] User can select, modify, or reject suggestions

### REQ-3: Due Date Estimation

**Given** a user creates a task without a due date
**When** the task content contains time indicators
**Then** the system suggests a due date when detectable

**Time Expression Detection:**
- "tomorrow" → tomorrow's date
- "next week" → Monday of next week
- "in 3 days" → date 3 days from now
- "by Friday" → upcoming Friday
- "end of month" → last day of current month

**Acceptance Criteria:**
- [ ] Due date suggestion appears when time expressions detected
- [ ] Suggestion is clearly marked as AI-generated
- [ ] Timezone is explicitly stated (UTC)
- [ ] Invalid or ambiguous time expressions are ignored

### REQ-4: Basic Task Decomposition

**Given** a user creates a task with a complex title
**When** the system detects multi-part work
**Then** the system suggests sub-tasks or action items

**Complexity Detection:**
- Multi-step keywords: "and", "also", "plus", "as well as"
- Compound actions: multiple verb-noun pairs
- Long titles (50+ characters with multiple concepts)

**Acceptance Criteria:**
- [ ] Sub-task suggestions returned as a list of titles
- [ ] Each sub-task is independently actionable
- [ ] Total sub-tasks limited to 5 maximum
- [ ] User can accept, modify, or reject sub-task suggestions

### REQ-5: Classification on Task Update

**Given** a user updates a task
**When** the title or description is modified
**Then** the system may re-analyze and suggest updated classifications

**Acceptance Criteria:**
- [ ] Re-classification triggered only on title/description changes
- [ ] User is notified of new suggestions
- [ ] Original classifications preserved unless user confirms changes
- [ ] Update history tracks classification changes

### REQ-6: Batch Classification

**Given** a user imports or creates multiple tasks
**When** batch classification is requested
**Then** the system processes all tasks and returns suggestions

**Acceptance Criteria:**
- [ ] All tasks in batch receive classifications
- [ ] Batch processing completes within 30 seconds for up to 50 tasks
- [ ] Results returned as a list with task IDs and suggestions
- [ ] Failures are isolated (one task failure doesn't crash batch)

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | /api/v1/ai/classify | Classify a single task (async) |
| POST | /api/v1/ai/classify-batch | Classify multiple tasks (async) |
| GET | /api/v1/ai/suggestions/{task_id} | Get suggestions for a task |

## Request/Response Schemas

### Classification Request

```python
class ClassificationRequest:
    title: str              # Required, task title
    description: str | None # Optional, task description
    suggest_priority: bool = True
    suggest_category: bool = True
    suggest_due_date: bool = True
    suggest_subtasks: bool = True
```

### Classification Response

```python
class ClassificationResponse:
    task_id: UUID
    priority: Suggestion[Priority] | None
    categories: list[CategorySuggestion]
    due_date: Suggestion[datetime] | None
    subtasks: list[str]
    applied: bool  # Whether user accepted suggestions
```

## Error Responses

| Status Code | Error Type | Description |
|-------------|------------|-------------|
| 400 | validation_error | Invalid input |
| 429 | rate_limit_exceeded | Too many classification requests |
| 500 | internal_error | AI service error |

## Non-Functional Requirements

### Performance
- Single classification: < 500ms p95 response time
- Batch classification (10 tasks): < 3s p95 response time
- Async processing for batch operations

### Reliability
- Graceful degradation if AI service unavailable
- Fallback to rule-based classification
- Retry logic with exponential backoff (max 3 retries)

### Cost Control
- Maximum 100 classifications per user per day (Phase I)
- Request throttling headers included in responses
