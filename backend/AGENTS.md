# Backend

## What this is

A FastAPI application that serves the PM app. It serves the static frontend at `/` and exposes API routes under `/api/`.

## Stack

- Python 3.12
- FastAPI with uvicorn
- uv for dependency management
- SQLite (added in Part 6)
- Runs in a single Docker container on port 8000

## File structure

```
backend/
  main.py           FastAPI app entry point
  pyproject.toml    project metadata and dependencies (uv-managed)
  static/           static files served at / (placeholder until Part 3 replaces with NextJS output)
  tests/
    test_main.py    pytest unit tests for API endpoints
```

## Running locally (outside Docker)

```bash
cd backend
uv pip install -e ".[dev]"
uvicorn main:app --reload
```

## Running tests

```bash
cd backend
uv run --with pytest,httpx2 pytest
```

## API routes

| Method | Path         | Description                  |
|--------|--------------|------------------------------|
| GET    | /api/hello   | Health check, returns `{"message": "hello"}` |
| GET    | /            | Serves static frontend       |

More routes will be added in Parts 4, 6, 8, and 9.

## Notes for agents

- The test dependency is `httpx2`, not `httpx`, on purpose. Starlette's `TestClient` deprecates `httpx` in favor of `httpx2` (Pydantic's successor fork, github.com/pydantic/httpx2, versioned 2.x). Do not switch it back to `httpx`.
- All API routes must be defined before the static file mount in `main.py` — FastAPI matches routes in declaration order, and the mount captures everything not already matched.
- In Part 3, `backend/static/` is replaced by the NextJS `out/` directory copied in during the Docker build. Do not add files to `backend/static/` after Part 3.
- In Part 6, a SQLite database file will be created at runtime. It should be stored outside the container (volume mount) to persist across restarts.
