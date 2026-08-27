# W02-D01 AI Usage Record

## Independent implementation boundary

- The standard-library HTTP Adapter and its tests were implemented by the learner before review.
- AI review began only after the learner requested verification of the completed independent implementation.
- The test review identified a FakeApplication failure-injection issue. The learner requested a minimal explanation and applied the change manually.

## AI-assisted architecture discussion

- Topic: separate FastAPI route definitions from concrete object assembly.
- Decision adopted by the learner: add an `api/bootstrap.py` composition root and make `api/app.py` a route/application-factory module.
- Rationale: keep concrete Repository construction out of the route layer and make the Adapter dependency explicit.
- AI did not run FastAPI, Uvicorn, OpenAPI, or any external service.

## Current evidence classification

- Standard-library Adapter tests: runtime evidence exists separately.
- FastAPI source integration: in progress / static review pending.
- FastAPI HTTP runtime: pending software and runtime verification.

## Follow-up review required

- Confirm `app.py` contains no concrete Repository or Session imports.
- Confirm `bootstrap.py` creates the concrete Repository, `TaskService`, and `TaskHttpAdapter`, then passes the Adapter into the app factory.
- Confirm the five routes remain available after the factory refactor.
- Record any AI suggestion that is rejected or manually changed during the next review.

## Learner decision: retained comparison comments

- The learner chose to retain the commented legacy composition snippet in `api/app.py` as a learning reference.
- It is not executable code and is excluded from the API-layer dependency assessment.
- Active, non-commented global wiring remains subject to normal review.

## Explicit full-code and direct-edit assistance

- After the independent Adapter stage, the learner explicitly requested complete code guidance for `create_app(adapter)` and `bootstrap.py`; this is not classified as closed-AI implementation.
- The learner later explicitly authorized direct editing of coding block 2. AI renamed three duplicate discovered test methods to `_example_...` helpers, preserving their bodies and all comments while restoring the fixed 10-test suite.
- AI identified and directly corrected a Pydantic version mismatch: the environment is Pydantic 1.10.14, so `model_config`/`model_dump()` were replaced with inner `Config`/`jsonable_encoder()`.
- Fixed W02-D01 suite: 10 tests passed. Full discovery: 69 tests with 2 unchanged W01 baseline failures; no W01 fix was applied.
