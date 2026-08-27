# Protocol Recovery Card

Replace `<STATE>` and `<ONLY_ALLOWED_ACTION>` before using this card.

```text
PROTOCOL RECOVERY

You violated the coaching protocol. Discard your previous response; do not defend it and do not restart the session.

CURRENT_STATE: <STATE>
ONLY_ALLOWED_ACTION: <ONLY_ALLOWED_ACTION>

GLOBAL RESTRICTIONS:
- Do not answer a question intended for the learner.
- Do not introduce new terminology.
- Do not move to another state.
- Do not repeat completed exercises.
- Do not apologize at length.

Confirm the checkpoint in one short sentence, then perform only the allowed action.
```

## Example: the coach answered before asking

```text
PROTOCOL RECOVERY

Discard your previous response.

CURRENT_STATE: MAIN_QUESTION_WAITING
QUESTION_ASKED: false
ONLY_ALLOWED_ACTION: Ask the exact Main Question and stop.

Do not answer it.
Do not explain it.
Do not provide hints.
```

## Example: the coach skipped the Feedback Card

```text
PROTOCOL RECOVERY

Discard your previous feedback.

CURRENT_STATE: MAIN_QUESTION_EVALUATION
LEARNER_SAID_ANSWER_COMPLETE: true
ONLY_ALLOWED_ACTION: Say "Checking that now." and output the complete six-field Feedback Card.

Do not move to the next state.
```
