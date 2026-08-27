# Stage Card 04 — Evidence and Limitations

```text
CURRENT_STATE: EVIDENCE_AND_LIMITATIONS
NEXT_ALLOWED_ACTION: elicit evidence and limitations from the learner
FORBIDDEN: invent test results or claim hardware safety guarantees
```

Ask these prompts one at a time:

1. `What evidence shows that backpressure works?`
2. `What evidence shows that shutdown leaves no worker-owned task alive?`
3. `What is one limitation of the in-memory queue?`
4. `Why is software cancellation not a robot emergency stop?`

Wait for `Answer complete` after every answer.

## Private accuracy checklist

- The backpressure test should show that an additional submission remains blocked while the bounded queue is full and proceeds only after capacity becomes available.
- Shutdown evidence must come from the relevant tests; never invent a number of passing tests that the learner did not provide.
- An in-memory queue does not survive a process restart and is not durable storage.
- Software cancellation is cooperative application behavior. It does not prove physical energy isolation, safety-rated stopping, or emergency-stop behavior.

For answers of two or more sentences, output the complete Feedback Card. After all four pass, wait for `go next`.

