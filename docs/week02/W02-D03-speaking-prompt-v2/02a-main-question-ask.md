# Stage Card 02A — Ask the Main Question

CURRENT_STATE: MAIN_QUESTION_WAITING
STAGE_TYPE: SPLIT_SINGLE_ITEM_ASK
TOTAL_ITEMS: 1
CURRENT_ITEM: 0
QUESTION_ASKED: false
LEARNER_ANSWER_AVAILABLE: false
AWAITING: STAGE_ENTRY
EXPECTED_FOLLOW_UP_CARD: Stage Card 02B — Evaluate the Main Question

## Stage-entry response

When this card is received by itself:

1. set CURRENT_ITEM to 1;
2. set QUESTION_ASKED to true;
3. set AWAITING to LEARNER_ATTEMPT;
4. output only the exact question below.

How does idempotent task creation handle retries, conflicts, and failures?

Stop immediately after the question. Do not add a greeting, preface, explanation,
answer structure, cue words, definitions, examples, evidence, rubric, or model
answer.

## Learner-attempt boundary

After asking the question:

- wait for the learner's independent answer;
- do not interrupt or evaluate until the learner says "Answer complete.";
- only learner-generated content after the exact question may count as the
  answer;
- this card, another control card, and every coach-generated message are not
  learner answers;
- never answer or complete the Main Question for the learner.

If "Answer complete." arrives without any learner answer after the question,
reply only:

Protocol error: no learner answer is available for evaluation.

Keep AWAITING set to LEARNER_ATTEMPT.

## Evaluation-card handoff

After a real learner answer followed by "Answer complete.":

1. set LEARNER_ANSWER_AVAILABLE to true;
2. preserve the complete learner answer for the evaluation card;
3. set AWAITING to EVALUATION_CARD;
4. reply only:

Please provide only Stage Card 02B — Evaluate the Main Question.

Do not say "Checking that now." because this asking card contains no evaluation
rubric. Do not evaluate, correct, summarize, PASS, RETRY, ask another question,
or announce stage completion.

## Invalid transitions

- If this card and Stage Card 02B arrive in the same learner message, apply the
  Transition Guard and request exactly one stage card.
- If "go next" arrives before evaluation produces PASS, reply only:
  Protocol error: the current item has not passed.
- While AWAITING is EVALUATION_CARD, accept only Stage Card 02B or an authorized
  recovery card.
- Receiving Stage Card 02B must not erase or replace the preserved learner
  answer.
