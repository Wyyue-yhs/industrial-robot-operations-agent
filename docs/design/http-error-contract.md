# W02-D01 HTTP Error Contract and API Composition Decision

## Status

- Standard-library `TaskHttpAdapter`: verified separately by `unittest`.
- FastAPI source integration: in progress; not run and not accepted as HTTP runtime evidence.
- FastAPI/Uvicorn/OpenAPI runtime: pending software installation and runtime verification.

## Stable error contract

Every API error response must have this shape:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "safe client message"
  }
}
```

| Situation | HTTP status | Error code |
|---|---:|---|
| Invalid request body, UUID, datetime, or enum | 422 | `INVALID_INPUT` |
| Task does not exist | 404 | `TASK_NOT_FOUND` |
| Route does not exist | 404 | `ROUTE_NOT_FOUND` |
| Duplicate task or state conflict | 409 | `TASK_CONFLICT` |
| Repository/infrastructure failure | 503 | `SERVICE_UNAVAILABLE` |
| Unexpected exception | 500 | `INTERNAL_ERROR` |

The 500 response must not include an exception message, traceback, password, connection string, or other internal detail.

## Architecture decision: route factory and composition root

Decision: keep FastAPI routes in `src/industrial_task_service/api/app.py` and place concrete object wiring in `src/industrial_task_service/api/bootstrap.py`.

```text
bootstrap.py
  concrete Repository -> W01 TaskService -> TaskHttpAdapter
                                      |
                                      v
                             app.create_app(adapter)
                                      |
                                      v
                                FastAPI routes
```

### Responsibilities

- `app.py` defines the application factory, route handlers, and conversion from `HttpResponse` to FastAPI JSON responses.
- `app.py` must not import or instantiate a concrete Repository, database Session, robot SDK, or PLC/AMR client.
- `bootstrap.py` is the only API-package module allowed to choose and construct concrete infrastructure for a future runtime.
- Each business route delegates to the injected `TaskHttpAdapter`; no route may reproduce validation, exception mapping, or state-machine rules.

### Evidence boundary

This decision is a source-level design record. It does not prove that FastAPI can import, that Uvicorn starts, that OpenAPI is served, or that any real HTTP request succeeds. Those claims remain pending until the designated dependency and runtime verification are executed.

### Learning-reference comments

The learner intentionally retains the commented legacy wiring snippet in `api/app.py` as a comparison aid. Because those lines are comments, they are not imports, object construction, or runtime behavior and are not an API-layer boundary violation. The snippet must remain commented; only active Python statements are used when reviewing the composition boundary.

### Current FastAPI/Pydantic compatibility

The existing Ubuntu environment provides FastAPI 0.101.0 with Pydantic 1.10.14. The source therefore uses the Pydantic v1-compatible inner `Config` class and FastAPI `jsonable_encoder()` instead of Pydantic v2-only `model_config` and `model_dump()`. OpenAPI generation was executed successfully; TestClient remains pending because HTTPX is not installed.
