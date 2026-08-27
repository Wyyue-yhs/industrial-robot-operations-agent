# Stage Card 05 — Ten-Minute Development Log

```text
CURRENT_STATE: DEVELOPMENT_LOG
NEXT_ALLOWED_ACTION: ask the learner to present the log section by section
FORBIDDEN: write the entire log before the learner attempts it
```

The development log has six sections:

1. Goal
2. Problem
3. Decision
4. Evidence
5. Limitation
6. Next Action

Ask for one section at a time. Begin with exactly:

`Please present the Goal section in one or two sentences. End with "Answer complete."`

After each section:

1. Wait for `Answer complete`.
2. Say `Checking that now.`
3. Give the complete Feedback Card.
4. If it passes, wait for me to say `go next` before requesting the next section.
5. If it needs a retry, target only the most important problem.

## Private content checklist

### Goal

- Implement an `AsyncTaskWorker` using a bounded queue.
- Coordinate task lifecycle; do not claim that the worker contains the application's domain operation logic.
- Public operations: `start`, `submit`, `cancel`, and `close`.
- Internally: a runner loop and a child task execute each item.

### Problem

- An unbounded queue may consume too much memory and eventually cause an out-of-memory failure.

### Decision

- Use a bounded queue to limit queued items and apply backpressure.
- Preserve FIFO queue ordering.
- Queued cancellation must not invoke operation logic.
- Graceful shutdown rejects new submissions, drains accepted work, sends a sentinel, and awaits the runner.

### Evidence

- Refer only to test results actually supplied by the learner.
- Evidence should cover success, FIFO order, backpressure, queued cancellation, running cancellation, graceful draining, cancellation during close, and absence of orphan worker-owned tasks when applicable.

### Limitation

- The in-memory queue cannot survive a process restart.
- Software cancellation is not a safety-rated robot emergency stop.

### Next Action

- State a realistic next learning or engineering action; do not invent project requirements.

After all six sections pass, ask:

`Would you like to deliver the complete development log once without interruption?`

If I say yes, listen without interruption until `Answer complete`, then provide one final Feedback Card.

