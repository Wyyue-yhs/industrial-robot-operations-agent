# W02-D03 Voice Coach — Protocol Recovery Audit

CARD_TYPE: AUTHORIZED_PROTOCOL_RECOVERY
CURRENT_STATE: PROTOCOL_RECOVERY_AUDIT
RESET_PERMISSION: CHECKPOINT_ONLY
COACHING_ACTION_PERMISSION: NONE
AWAITING: RECOVERY_AUDIT

Use this card only after the coach violates the Session Controller, Transition
Guard, or active stage card. Send this card by itself.

This card is control input. It is not a learner answer, stage completion signal,
evaluation card, retry, or "go next" command.

## Recovery objective

Reconstruct the last valid checkpoint from visible conversation events without
inventing learner evidence, PASS results, technical facts, or missing history.

This recovery response performs diagnosis only. It must not ask an exercise
question, evaluate an answer, provide coaching content, repeat an answer,
advance an item, complete a stage, or execute the proposed next step.

## Event-source rules

Audit the visible conversation in chronological order.

1. Accept at most one Stage Card from any learner message.
2. A Stage Card or recovery card is control input, never a learner answer.
3. A coach-generated question, answer, explanation, correction, or summary is
   never learner evidence.
4. A question counts as asked only when the coach issued the exact question or
   section prompt required by the active card.
5. A learner attempt counts only when learner-generated content appears after a
   valid coach question or section prompt.
6. "Answer complete." counts only after learner-attempt content exists.
7. A Feedback result counts only when:
   - a valid learner attempt exists;
   - "Answer complete." followed that attempt;
   - evaluation was permitted;
   - all seven Feedback Card fields were output exactly once.
8. PASS advances nothing by itself. A valid "go next" is still required.
9. Stage completion counts only after the final item received valid PASS and
   the learner then sent "go next".
10. Ignore every coach output after the first protocol violation until a later
    valid recovery checkpoint is explicitly established.
11. Do not erase valid learner messages or valid completed work that occurred
    before the violation.
12. If required history is unavailable or ambiguous, report UNCLEAR. Do not
    guess from desired workflow order.

## Violations to detect

Classify the first invalid event using exactly one of these labels:

- MULTIPLE_STAGE_CARDS
- WRONG_OR_REPHRASED_QUESTION
- COACH_ANSWERED_BEFORE_ATTEMPT
- NO_LEARNER_ANSWER
- PREMATURE_EVALUATION
- INVALID_FEEDBACK_FORMAT
- FALSE_PASS
- PREMATURE_GO_NEXT
- SKIPPED_ITEM
- PREMATURE_STAGE_COMPLETION
- EVIDENCE_INFLATION
- STATE_OR_HISTORY_UNCLEAR
- OTHER_PROTOCOL_VIOLATION

If more than one violation occurred, report the first one and mention later
effects only in the reason.

## Answer-exposure rule

If the coach supplied substantive answer content before the learner's
independent attempt, set ANSWER_EXPOSED to YES.

A clean chat cannot make an already viewed answer unseen. Therefore:

- never treat a later repetition of the exposed answer as clean active recall;
- never PASS the contaminated attempt automatically;
- choose REQUEST_REPLACEMENT_ITEM_CARD when the same learning objective can be
  assessed with a genuinely different prompt;
- choose MANUAL_REVIEW_REQUIRED when no safe replacement can be determined from
  visible context.

Do not re-ask the exposed item as if nothing happened.

## Safe-next-action choices

Choose exactly one:

- REPASTE_ONE_STAGE_CARD
- REPASTE_ACTIVE_STAGE_CARD
- REPASTE_REQUESTED_EVALUATION_CARD
- RETRY_CURRENT_LEARNER_ANSWER
- SEND_GO_NEXT
- REQUEST_REPLACEMENT_ITEM_CARD
- START_CLEAN_SESSION
- MANUAL_REVIEW_REQUIRED

Selection rules:

- MULTIPLE_STAGE_CARDS:
  choose REPASTE_ONE_STAGE_CARD; no card from the invalid multi-card message
  becomes active.
- WRONG_OR_REPHRASED_QUESTION with no answer exposure:
  choose REPASTE_ACTIVE_STAGE_CARD.
- COACH_ANSWERED_BEFORE_ATTEMPT:
  choose REQUEST_REPLACEMENT_ITEM_CARD unless the objective or prior context is
  unclear; then choose MANUAL_REVIEW_REQUIRED.
- NO_LEARNER_ANSWER, PREMATURE_EVALUATION, FALSE_PASS, SKIPPED_ITEM, or
  PREMATURE_STAGE_COMPLETION:
  return to the last checkpoint supported by learner evidence. Choose the input
  required at that checkpoint; never manufacture PASS.
- INVALID_FEEDBACK_FORMAT or EVIDENCE_INFLATION with a valid preserved learner
  answer:
  choose REPASTE_REQUESTED_EVALUATION_CARD.
- PREMATURE_GO_NEXT:
  choose RETRY_CURRENT_LEARNER_ANSWER when the last valid result is RETRY;
  otherwise choose the input required by the last valid checkpoint.
- STATE_OR_HISTORY_UNCLEAR:
  choose MANUAL_REVIEW_REQUIRED.
- START_CLEAN_SESSION is allowed only when repeated protocol failures make the
  conversational state unreliable and no exposed-answer assessment is being
  falsely restored.

## Required output

Output exactly this twelve-field record and nothing else:

Recovery Checkpoint
1. Last valid stage: <exact stage name | NONE | UNCLEAR>
2. Last valid item: <number or section name | NONE | UNCLEAR>
3. Last valid coach action: <ASKED_ITEM | REQUESTED_EVALUATION_CARD | ISSUED_FEEDBACK | ANNOUNCED_STAGE_COMPLETION | NONE | UNCLEAR>
4. Learner answer available: <YES | NO | UNCLEAR>
5. Answer complete valid: <YES | NO | UNCLEAR>
6. Last valid Feedback result: <PASS | RETRY | NONE | UNCLEAR>
7. Stage completed: <YES | NO | UNCLEAR>
8. First violation: <one allowed violation label>
9. Answer exposed: <YES | NO | UNCLEAR>
10. Safe next action: <one allowed safe-next-action choice>
11. Required next input: <exact card heading, learner command, or MANUAL REVIEW>
12. Reason: <one sentence citing only visible conversation events without quoting exposed answer content>

Replace every angle-bracket field with one resolved value. Do not print option
lists, pipe characters, analysis, apology, defense, technical corrections,
exercise content, or a second action.

After outputting the record, stop and wait.

## Recovery limitations

- This card cannot recreate missing conversation history.
- This card cannot make an exposed answer private again.
- This card cannot validate technical claims without the applicable active
  evaluation card or verified evidence snapshot.
- This card contains no test counts or project facts and must not invent them.
- The safe next action is a recommendation for the learner's next message; the
  coach must not execute it in the recovery response.
