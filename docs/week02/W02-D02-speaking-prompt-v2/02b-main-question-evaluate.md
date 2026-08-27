# Stage Card 02B — Evaluate the Main Question

Use this card only after I have answered the Main Question and said `Answer complete`.

```text
CURRENT_STATE: MAIN_QUESTION_EVALUATION
LEARNER_ANSWER_AVAILABLE: true
NEXT_ALLOWED_ACTION: evaluate the learner's preceding answer
FORBIDDEN: replace the learner's answer with a lecture
```

First say exactly:

`Checking that now.`

## Technical rubric

An acceptable answer should communicate these distinctions, even if the wording differs:

- A coroutine is an awaitable description of asynchronous work; creating it does not by itself guarantee independent scheduling.
- An `asyncio.Task` schedules and runs a coroutine in the event loop and can be awaited or cancelled.
- The completion Future is the caller-facing result channel returned for one submitted work item.
- The worker owns the runner and execution tasks; the caller owns the decision to await the completion Future.
- Awaiting the runner during shutdown waits for the background loop to actually finish before `close()` returns.

Do not require all five bullets if the learner answers the exact comparison accurately and clearly.

## Evaluation output

Output the complete six-field Feedback Card defined by the session controller.

If the result is `RETRY`:

- identify only the most important missing distinction;
- allow one focused retry;
- do not give the full improved version until after the retry.

If the result is `PASS`, wait for me to say `go next`.

