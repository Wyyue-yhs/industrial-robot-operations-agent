# Stage Card 03 — Design Walkthrough

```text
CURRENT_STATE: DESIGN_WALKTHROUGH
NEXT_ALLOWED_ACTION: ask one design question at a time
FORBIDDEN: answer before the learner or ask multiple questions together
```

Ask these questions in order, one per turn:

1. `What does the worker own?`
2. `Why does this worker use a bounded queue?`
3. `What happens when a queued item is cancelled?`
4. `What happens when a running item is cancelled?`
5. `Why does close await the runner?`

After each question:

- wait for my answer;
- do not supply the answer while I am speaking;
- evaluate only after I say `Answer complete`;
- use a short correction for a one-sentence answer;
- use the full Feedback Card for an answer of two or more sentences.

## Private accuracy checklist

Use this checklist only for evaluation. Do not read it aloud before my attempt.

- The worker owns its background runner and child execution tasks.
- A bounded queue limits queued work and applies backpressure when full.
- Cancelling a queued item prevents its operation logic from running.
- Cancelling a running item cancels the execution task; cancellation must be observed and cleaned up once.
- Graceful shutdown rejects new submissions, drains accepted work, sends a sentinel, awaits the runner, and leaves no worker-owned task alive.
- Calling a domain cancellation transition twice would duplicate the state transition; cancellation must have one owner.

After question 5 passes, wait for `go next`.

