

# Phase 1 Evidence

## W01-D01

- Ubuntu/Python/Git versions:
  Ubuntu 24.04.4 LTS on WSL2; Python 3.12.3; Git 2.43.0.

- Task A start/end time and raw commit:
  Exact start/end time was not accurately recorded.
  Raw baseline commit: d1b1131.

- Task A completed requirements:
  Implemented required-field validation, whitespace cleanup, station ID
  normalization, strict integer priority validation, OPEN-status validation,
  duplicate detection, accepted-order sorting, and input immutability.

- Task B first failing output:
  The first retained failure was a PyCharm/WSL runner error:
  FileNotFoundError for /tmp/.../tests/test_attempt.py.
  A separate first business-logic failure output was not preserved.

- Debugger/traceback steps:
  1. Read the traceback from its final exception line.
  2. Confirmed that PyCharm was looking for a nonexistent temporary test path.
  3. Replaced the broken native test configuration with a Python module
     configuration using `python3 -m unittest`.
  4. Replaced the relative tests path with the absolute Ubuntu tests path.
  5. Reran the complete test suite and confirmed exit code 0.

- Fixed test output:
  `Ran 6 tests in 0.000s`
  `OK`
  `Process finished with exit code 0`

- Normal, boundary, and failure evidence:
  Normal work-order processing and sorting passed.
  Missing fields and bool priority values were rejected.
  Blank station, non-OPEN status, duplicate ID, blank order ID,
  unsupported attempt status, and caller-list immutability were tested.

- Official-document queries:
  Python Packages x1;
  Packaging Python Projects x1;
  pyproject.toml specification x1;
  unittest x1;
  typing x1.

- Three Python gaps:
  1. Python truthiness, including `if not value`.
  2. Mutable default arguments and copying caller-provided lists.
  3. Python collection and type semantics, including list comprehensions,
     dictionaries, sets, and why bool must not be accepted as int here.

- AI used after independent blocks:
  AI was used after the independent Task A baseline was saved.
  It was used for error explanations, code review, test suggestions,
  Python/Java comparisons, and PyCharm WSL configuration diagnosis.
  Task A and Task B final implementations were completed with AI coaching.

- AI suggestion rejected or changed:
  Recreating the WSL interpreter and adding path mappings did not fix the
  PyCharm `/tmp/...` test-runner problem.
  That approach was abandoned and replaced with a normal Python module
  configuration running `python3 -m unittest`.

- Unverified software:
  pip, pytest, Ruff, coverage.py, and WSL proxy download connectivity remain
  pending/unverified. They are not blockers for W01-D01.

- Self-assessment score:
  90/100.
  The required behavior and tests pass, but independent Python implementation,
  debugging evidence preservation, and Python code fluency still need improvement.

- Overtime:
  Night overtime was used. This will be avoided in the following study days.

- Tomorrow's first action:
  Read the W01-D02 task document, then begin Enum, dataclass, and input
  validation work without installing unrelated robot-development software.

## W01-D02

- Goal:
  Implemented an immutable and validated inspection-task domain model with
  whitelisted state transitions and stable serialization.

- Deliverables:
  `domain.py`, `test_domain.py`, and `domain-contract.md`.

- Test evidence:
  D02 fixed tests: 8/8 passed.
  Full D01+D02 regression: 14/14 passed.

- Evidence files:
  `evidence/w01_d02/unittest-domain.txt`
  `evidence/w01_d02/unittest-all.txt`

- AI assistance:
  AI was used for Python concept explanations, incremental hints, code review,
  traceback analysis, and PyCharm/WSL diagnosis.

- Independent checkpoints:
  The planned 90-minute and 180-minute checkpoint files were not preserved.
  They were not recreated after the fact.

- Unverified software:
  Pydantic, pytest, and Ruff were not installed or claimed as validated.
- 
- English learning log:
- I implemented W01-D02. 
- The parse_inspection_task function acts as a validation boundary for untrusted external payloads. 
- It checks required fields and creates an immutable InspectionTask. 
- A key domain invariant requires deadline to be later than created_at.
- The ALLOWED mapping uses TaskStatus members to define whitelisted transitions, 
- and terminal states cannot restart. 
- Each valid transition returns a new task and an immutable event. 
- The serialization functions produce JSON-friendly dictionaries. 
- A Pydantic schema validates external fields' shapes, types, and basic formats and reports errors. 
- The external input model and internal domain model should work together, 
- but we should neither put every business rule into 
- the interface schema nor allow raw dictionaries to enter 
- the domain core directly. Eight tests provide evidence.

  `fe2d4f6` — `2026/7/28/17:46 finish d02`

## W01-D03

- Goal:
  Isolated TaskService from persistence through a structural TaskRepository
  Protocol and implemented an in-memory Repository with stable exception
  boundaries.

- Environment and D02 regression:
  Ubuntu 24.04 on WSL2 with Python 3.12.3.
  D02 fixed regression: 8/8 passed.

- Independent timing:
  The exact independent start, 90-minute checkpoint, and 180-minute checkpoint
  were not preserved and were not recreated after the fact.
  Final evidence end time: `2026-07-29T19:10:00+08:00`.

- Repository contract:
  `create`, `get`, `save_transition`, and `list_events` were frozen for D04.
  Updating the task and appending the event form the future database transaction
  boundary.

- Test evidence:
  D03 fixed Repository and Service tests: 10/10 passed.
  Full D01+D02+D03 regression: 24/24 passed.
  Final output: `evidence/w01_d03/unittest-final.txt`.

- Normal evidence:
  Task registration, retrieval, legal transition, task persistence, and event
  persistence passed.

- Boundary evidence:
  Duplicate IDs were rejected, events were returned as immutable tuples, and a
  structurally compatible RecordingRepository worked without inheriting from
  TaskRepository.

- Failure evidence:
  Missing IDs raised TaskNotFound with KeyError retained as `__cause__`.
  Stale transitions raised TaskConflict.
  Unknown OSError failures were translated to RepositoryFailure with the original
  exception retained.
  Illegal domain transitions remained ValueError and were not relabelled as
  Repository failures.

- Dependency evidence:
  TaskService depends on TaskRepository and does not import
  InMemoryTaskRepository, SQLAlchemy, or FastAPI.

- Evidence level:
  E1 in-memory Fake only. No SQL or PostgreSQL behavior was claimed.

- AI assistance:
  AI was used for concept explanations, layered hints, code review, traceback
  analysis, exception-chain diagnosis, tuple-return explanation, and CRLF
  diagnosis. Exact independent-block timing was not preserved. AI also provided phrase scaffolding and a language review for the English learning log.

- AI suggestion rejected or changed:
  The suggestion to delete the commented previous tuple-index implementation was
  rejected. The comment was intentionally retained as a personal learning record:
  `self._repository.save_transition(update[0], update[1])`.

- Technical terms:
  protocol, structural typing, repository, dependency inversion, constructor
  injection, domain error, exception chaining, transaction boundary, stale
  update, in-memory fake.

- English learning log:

  Today, I learned about `Protocol` and `@runtime_checkable`. A Protocol can
  help me define a structural contract without inheriting from a base class.
  The `@runtime_checkable` decorator allows a limited runtime check using
  `isinstance()`. TaskService depends on an abstraction rather than a concrete
  repository implementation. I practiced preserving known application errors
  while translating unexpected infrastructure errors. I used
  `raise ... from exc` to retain the original cause for debugging. The
  in-memory Fake helped me verify behavior and substitution. However, it does
  not prove database transaction behavior. These skills will help me build
  more maintainable services and design clearer systems.

- Unverified software:
  SQLAlchemy, PostgreSQL, pytest, and Ruff remain uninstalled or unverified.
  They were not required or claimed as validated for W01-D03.

- D04 input:
  Keep `create`, `get`, `save_transition`, and `list_events` unchanged.
  Implement database mapping without changing TaskService.

- Code commit:
  `3d0a883` — `w01_d03 finished at 2026/7/29:19:05`.

- Self-assessment:
  Provisional 97/100. All functional and regression gates passed; three points
  were deducted because the planned start, 90-minute, and 180-minute checkpoint
  timestamps were not preserved.

# W01-D04 Evidence

## Evidence status

| Evidence level | Status | Actual evidence | Limitation |
|---|---|---|---|
| SQLAlchemy design/static review | 通过 | Reviewed `models.py`, `mappers.py`, and `sql_repository.py` | Static review alone does not prove SQL execution |
| Standard-library memory contract | 通过 | 5 tests passed; raw output: `evidence/week01/day04/unittest.txt` | Does not prove ORM or database behavior |
| SQLite ORM | 通过 | 2 integration tests passed with `sqlite+pysqlite:///:memory:` | Does not prove PostgreSQL dialect, driver, or permissions |
| PostgreSQL ORM | 通过 | 2 integration tests passed using psycopg, `app_user`, and local `taskdb` | Does not prove production performance or high availability |

## Contract checks

- `create`, `get`, `save_transition`, and `list_events` remain available.
- Failure injection leaves the task `PENDING` and the event list empty.
- SQLite and PostgreSQL evidence are recorded separately.

## Debug evidence

- Technique: `breakpoint()` before the event commit callback.
- Observation: persisted task status remained `PENDING`; persisted event list remained empty; staged task status was `APPROVED`.
- Result: callback failure did not commit staged changes.

## English development log

In W01-D04, I implemented four repository operations in SqlTaskRepository:
create, get, save_transition, and list_events.

TaskRow and TaskEventRow are persistence models, while mappers convert data to and from domain models.
In SqlTaskRepository, I use a sessionmaker to create sessions.
The `with self._factory.begin() as session` block defines the transaction boundary.

The repository uses one transaction to update the task status and insert the event together.
Without this transaction boundary, a successful task status update and a failed event insert would cause data inconsistency.
If event insertion fails, the transaction rolls back and keeps the task status unchanged.

The primary key provides a unique constraint for task IDs.
Five in-memory tests, two SQLite tests, and two PostgreSQL tests passed.
However, these tests do not prove production-level concurrency, performance, or high availability.

## End-of-day record

- Independent work:
- AI assistance:
- AI suggestion modified or rejected:
- Most important bug and root cause:
- Unverified items:
- First action for W01-D05:

# W01-D05 Evidence

## Test evidence

- Fixed executor test command:

  ```bash
  PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_executor_stdlib.py' -v
  Result: 7/7 tests passed in 0.007 seconds.

Verified paths:
first-attempt success and required JSON log fields;
transient failure followed by successful retry;
exact retry-exhaustion attempt budget and fake backoff delays;
permanent-error propagation without retry;
total timeout returning timed_out;
cancellation propagation and cleanup;
invalid budgets and blank identifiers rejected.

Executor contract
The executor uses one total timeout for attempts and retry backoff.
Only TransientExecutionError is retryable.
Maximum attempts are 1 + retry_limit; the final failed attempt does not sleep.
PermanentExecutionError is recorded and propagated without retry.
CancelledError is recorded, cleanup runs in finally, and cancellation propagates to the caller.
JSON Lines audit events contain event_type, task_id, correlation_id, and attempt.
The executor does not import Session, Engine, or ORM Row types.
Evidence boundary
The tests verify in-process software behavior with fake operations.
A timeout means that the caller stopped waiting; it does not prove that a real AMR physically stopped.
The evidence does not prove Gateway cancellation confirmation, physical emergency-stop behavior, safety-interlock reset, network reliability, or production deployment.
Technical English and speaking practice
Practised: total timeout, retry budget, transient failure, cancellation propagation, correlation ID, audit event, and JSON Lines.
Key correction: use The correlation ID is a stable identifier shared by every event and attempt in one execution.
Key evidence sentence: These tests verify in-process software behavior, but they do not prove that a real AMR physically stopped.
Speaking-practice result: 74/100. Main review points: exact technical terms, singular/plural agreement, the backoff formula, and retry_exhausted.
Independent work and AI record

Independent work: finished executor.py

AI assistance after the independent blocks: review code ,and help me fix bug

AI suggestion rejected or changed:

Most important bug and root cause:in the d05.md

Remaining D05 evidence work
evidence/week01/day05/unittest.txt: not yet saved.
evidence/week01/day05/events.jsonl: not yet saved.
docs/week01/day05_evidence.md: not yet created or verified.
Full regression and final Git review: not yet run.

## English development log

In W01-D05, I implemented an async executor for software tasks. The executor uses one total timeout for the first attempt, retry backoff delays, and the final attempt. Only transient errors may be retried, and the total attempts are limited by `1 + retry_limit`.

 I used fake sleep in tests to verify exponential backoff without real waiting.
 Permanent errors are logged and propagated without retry. 

When a task is cancelled, the executor records the cancellation, runs cleanup exactly once, and propagates `CancelledError`. 

Every audit event is recorded as a JSON line with an event type, task ID, correlation ID, and attempt number. 

Seven standard-library tests passed in 0.007 seconds. However, the tests verify in-process software behavior only; they do not prove that a real AMR stopped or that a safety interlock was reset.