# W01-D03 Repository Contract

## Evidence boundary

This contract was verified with an in-memory Fake using Python standard-library
tests. It does not prove SQLAlchemy, PostgreSQL, database transaction, isolation,
locking, or concurrent-update behavior.

## TaskRepository

### create

- Accepts a new `InspectionTask`.
- The task ID must not already exist.
- A duplicate ID raises `DuplicateTask`.
- A successful create initializes both task storage and event storage.

### get

- Returns the stored immutable `InspectionTask`.
- A missing ID raises `TaskNotFound`.
- The underlying `KeyError` is retained as `__cause__`.

### save_transition

- Accepts an updated task and its corresponding event.
- The task ID and event task ID must match.
- The stored current status must equal `event.from_status`.
- The updated task status must equal `event.to_status`.
- A stale or inconsistent update raises `TaskConflict`.
- Validation must happen before mutating stored state.

### list_events

- Returns an immutable `tuple[TaskEvent, ...]`.
- It must not expose the internal mutable event list.
- A missing task raises `TaskNotFound` and retains the underlying cause.

## D04 transaction boundary

Updating the task and appending its event form one atomic transaction boundary.
The D04 database implementation must keep the following methods unchanged:

- `create`
- `get`
- `save_transition`
- `list_events`