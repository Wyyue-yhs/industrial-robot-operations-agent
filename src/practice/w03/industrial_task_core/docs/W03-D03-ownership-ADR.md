# ADR-001: ExecutionSession ownership

- Status: accepted
- Date: 2026-08-24
- Scope: W03-D03 software-session cleanup only

## Context

ExecutionSession must release an acquired software resource exactly once on
normal return, exception unwinding, explicit close, and software cancellation.
A failed construction must not record acquisition or release. This contract
does not control an emergency stop, PLC interlock, brake, safety door, or any
other physical safety state.

## Decision

| Resource/state | Owner | Observer | Release point | Failure path |
|---|---|---|---|---|
| task_id_ value | ExecutionSession | callers through task_id() | object destruction | empty ID is rejected before acquisition |
| session responsibility | ExecutionSession | SessionAudit records effects | idempotent close() or destructor fallback | stack unwinding reaches the same cleanup path |
| SessionAudit object | caller | ExecutionSession through a reference | caller controls its lifetime | caller must outlive the session |

The session is neither copyable nor movable because this exercise requires one
stable owner for one session identity. Automatic storage is the default. A
unique_ptr is appropriate only when the unique owner itself needs dynamic
storage or ownership transfer. A raw pointer or reference may observe but must
not own the session.

shared_ptr is not used because there are no multiple, independent owners that
must jointly extend the session lifetime. Reference-count convenience is not a
valid ownership reason. If a future design has real shared owners, observers
that can form a back edge must use weak_ptr; object state would still need
separate synchronization in concurrent code.

## Consequences

- close() is idempotent and is the single cleanup implementation.
- The destructor is noexcept and delegates to close().
- Diagnostic event insertion failure is contained by the cleanup path.
- The caller must keep SessionAudit alive longer than ExecutionSession.
- Physical safety actions remain on an explicit, independently verified safety
  path and never occur implicitly in this destructor.
