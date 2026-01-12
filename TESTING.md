# Testing Guide

This document explains how to run the integration tests and what they cover.

## Running the tests

From the repository root:

```bash
# Run integration tests only
pytest tests/test_integration_workflow.py -v

# Run with coverage
pytest tests/test_integration_workflow.py --cov=apps --cov-report=html
```

## What the tests cover

### Integration workflow tests

These tests verify end-to-end user workflows with database interactions:

1. **Login and search workflow**
   - User authenticates via `/api/token/` and receives a JWT.
   - Uses the token to call the patient search endpoint.
   - Confirms search results match filters.

2. **Search and chat workflow**
   - User performs a patient search (creates a `SearchHistory` entry).
   - Attempts a chat request with `LLM_ENABLED=false` (avoids external calls).
   - Verifies that `SearchHistory` records both the search and chat attempts.

### Database interactions

- Tests create `Patient`, `User`, and `SearchHistory` records.
- Tests use an in-memory SQLite database for speed.
- Tests verify that filters and queries return expected results.
- Tests audit trail creation (`SearchHistory`).

### Separation

- Integration tests live in `tests/test_integration_workflow.py`.
- They are clearly separated from unit tests.
- They do not use external services (LLM disabled).

## Environment

- Tests use `config.settings.test` (in-memory SQLite, migrations disabled).
- Tests run with `pytest-django` and `@pytest.mark.django_db`.
- No external dependencies are required.
