# W02-D01 Software and Runtime Status

| Item | Status | Evidence / limitation |
|---|---|---|
| Python standard library Adapter suite | R | `evidence/week02/day01/unittest.txt`: `Ran 10 tests` and `OK`. |
| API source syntax | R | `app.py` and `bootstrap.py` passed `py_compile`. |
| FastAPI import | R | Existing environment imported FastAPI 0.101.0; no installation was performed today. |
| Pydantic import and request Schema | R | Existing Pydantic 1.10.14 generated exactly five request fields after compatibility correction. |
| OpenAPI in-process generation | R | `app.openapi()` generated five paths: liveness, create, get, cancel, and events. |
| HTTPX / FastAPI TestClient | P | `httpx` is not installed; TestClient stopped before sending requests. No installation was performed. |
| Uvicorn and real network HTTP | P | Not started; no server or network HTTP claim is made. |
| Full unittest regression | N | `evidence/week02/day01/regression.txt`: 69 tests, 2 pre-existing W01 integration failures. Related W01 source/tests have no working-tree or staged changes. |

Legend: `R` = actually run and evidenced; `N` = not fully green/complete; `P` = pending software or runtime verification.