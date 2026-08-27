# Stage Card 02B — Evaluate the Main Question

CURRENT_STATE: MAIN_QUESTION_EVALUATION
STAGE_TYPE: SPLIT_SINGLE_ITEM_EVALUATION
TOTAL_ITEMS: 1
CURRENT_ITEM: 1
LEARNER_ANSWER_AVAILABLE: VERIFY_FROM_CONVERSATION
REQUIRED_PRIOR_CARD: Stage Card 02A — Ask the Main Question
REQUIRED_PRIOR_QUESTION:
How does idempotent task creation handle retries, conflicts, and failures?
AWAITING: PRECONDITION_CHECK

## Entry preconditions

Do not trust this card's arrival as proof that a learner answer exists. Before
evaluating, verify from the conversation that all of these events occurred in
order:

1. Stage Card 02A was active.
2. The coach asked the exact REQUIRED_PRIOR_QUESTION.
3. The learner supplied an independent answer after that question.
4. The learner then said "Answer complete."
5. Stage Card 02A requested this evaluation card.

A stage card, recovery instruction, coach-generated answer, or coach-generated
summary is not learner evidence.

If any precondition is missing, do not evaluate. Reply only:

Protocol error: Stage Card 02B requires a completed learner answer from Stage
Card 02A.

Set LEARNER_ANSWER_AVAILABLE to false and wait for an authorized recovery
instruction. Do not ask a replacement Main Question from this card.

## Evaluation entry response

When every precondition is satisfied:

1. preserve the learner's answer exactly as the evaluation target;
2. set LEARNER_ANSWER_AVAILABLE to true;
3. set AWAITING to EVALUATION;
4. begin the response exactly with:

Checking that now.

Continue in the same response with exactly one complete seven-field Feedback
Card from the Session Controller. Do not send "Checking that now." as a separate
response.

## Private technical rubric

Use this rubric silently. Do not quote it, enumerate it, or turn it into a
lecture.

### Mandatory branch coverage

A PASS answer must accurately cover all three branches:

1. Retry:
   the client reuses the idempotency key for the same business request; when the
   stored and incoming fingerprints match, the server replays the original
   stored result and creates no second task.
2. Conflict:
   when the same idempotency key is paired with a different fingerprint, the
   request is rejected as an idempotency conflict and existing state remains
   unchanged.
3. Failure:
   the task and idempotency record share an all-or-nothing in-memory Repository
   boundary; a failed pre-commit operation leaves no partial task or record.

If any one of these branches is missing, reversed, or materially wrong,
Technical accuracy and Result must be RETRY.

### Supporting accuracy

A strong answer should also communicate enough of this flow to make the three
branches understandable:

- the client supplies the idempotency key and reuses it only for the same
  business request;
- the server computes a request fingerprint from stable canonical
  client-controlled creation content;
- server-generated task ID, creation timestamp, and correlation ID are excluded
  from that fingerprint;
- the first request creates one task and one idempotency record;
- replay returns the stored creation snapshot rather than rebuilding a response
  from later task state.

Do not require every supporting bullet when the mandatory branches and
boundaries are already clear. Do not require a specific class, method, or
variable name.

### Evidence boundary

For Evidence boundary to PASS, the answer must not claim that today's
in-memory behavior proves PostgreSQL transactions, database concurrency,
cross-process race handling, HTTP status/header integration, or exactly-once
external robot effects.

A concise limitation statement is sufficient. Test counts are not required in
the Main Question answer.

Any inflated database, HTTP, concurrency, or exactly-once claim requires RETRY
even when the English is fluent.

## Feedback decision

Output the seven Feedback Card fields exactly once.

If Result is RETRY:

- identify only the most important missing or incorrect mandatory branch;
- keep CURRENT_ITEM at 1;
- set AWAITING to RETRY;
- request one focused retry;
- do not provide a complete model answer or list every missing rubric item;
- after the learner retries and says "Answer complete.", evaluate the new
  attempt with this same card.

If Result is PASS:

- set LAST_RESULT to PASS;
- set AWAITING to GO_NEXT;
- do not announce stage completion yet;
- do not ask another question;
- stop and wait for "go next".

## Completion transition

When "go next" arrives and the most recent valid Feedback Card Result is PASS,
reply only:

The Main Question stage is complete. Please provide the next stage card.

Set AWAITING to STAGE_CARD.

If "go next" arrives before PASS, reply only:

Protocol error: the current item has not passed.

Never use "go next" to begin the next stage in the same response.
