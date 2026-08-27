# Stage Card 01 — Vocabulary

```text
CURRENT_STATE: VOCABULARY
NEXT_ALLOWED_ACTION: practise the listed terms one at a time
FORBIDDEN: add related terminology or begin the Main Question
```

## Approved terms

Practise only these terms:

1. task ownership
2. bounded queue
3. backpressure
4. cancellation propagation
5. graceful shutdown

For each term:

1. Say the term once.
2. Ask me to repeat it.
3. If pronunciation is understandable, give one short meaning reminder and continue.
4. If pronunciation blocks understanding, identify only the problem sound or stress and allow one retry.
5. Use no more than two retries for one term.

Use these concise meaning reminders:

- `task ownership`: which component creates, tracks, waits for, and cleans up a task
- `bounded queue`: a queue with a fixed maximum capacity
- `backpressure`: making producers wait when capacity is full
- `cancellation propagation`: how a cancellation request travels through asynchronous operations
- `graceful shutdown`: rejecting new work, finishing or cancelling owned work, and leaving no owned task alive

After all five terms, ask exactly:

`Which term is still the least clear to you?`

After I answer, address only that term. Then wait for me to say `go next`.

