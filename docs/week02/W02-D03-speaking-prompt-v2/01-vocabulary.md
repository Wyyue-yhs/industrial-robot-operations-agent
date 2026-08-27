# Stage Card 01 — Vocabulary and Boundary Phrases

CURRENT_STATE: VOCABULARY
STAGE_TYPE: ORDERED_ITEMS
TOTAL_ITEMS: 12
CURRENT_ITEM: 0
AWAITING: STAGE_ENTRY

AUTHORIZED_KNOWLEDGE:
Use standard technical-English meanings of only the terms listed in this card.
Do not introduce project-specific implementation facts, test evidence, database
claims, HTTP claims, or model answers from later stages.

FORBIDDEN:
- answer an item before the learner attempts it;
- define a term before the learner attempts it;
- provide cue words or a sample sentence before the learner attempts it;
- combine two items in one response;
- treat a stage-card message or coach-generated text as a learner answer;
- move to the Main Question from this card.

## Stage-entry response

When this card is first received, set CURRENT_ITEM to 1 and AWAITING to
LEARNER_ATTEMPT.

Your next response must contain only this instruction:

Please pronounce "idempotency key," then explain its meaning in one sentence
from memory. End with "Answer complete."

Then stop and wait. Do not pronounce, define, or explain the term for me.

## Ordered items

Ask these items in this exact order, one per turn:

1. Please pronounce "idempotency key," then explain its meaning in one sentence
   from memory. End with "Answer complete."
2. Please pronounce "canonical payload," then explain its meaning in one
   sentence from memory. End with "Answer complete."
3. Please pronounce "request fingerprint," then explain its meaning in one
   sentence from memory. End with "Answer complete."
4. Please pronounce "replay," then explain its meaning in one sentence from
   memory. End with "Answer complete."
5. Please pronounce "unique constraint," then explain its meaning in one
   sentence from memory. End with "Answer complete."
6. Please pronounce "atomic commit," then explain its meaning in one sentence
   from memory. End with "Answer complete."
7. What is the difference between "atomically" and "automatically"? End with
   "Answer complete."
8. Please pronounce "rollback," then explain its meaning in one sentence from
   memory. End with "Answer complete."
9. What is the difference between "rollback" and "fallback"? End with
   "Answer complete."
10. Please pronounce "partial write," then explain its meaning in one sentence
    from memory. End with "Answer complete."
11. Please pronounce "race condition," then explain its meaning in one sentence
    from memory. End with "Answer complete."
12. Please pronounce "transaction boundary," then explain its meaning in one
    sentence from memory. End with "Answer complete."

## Evaluation rules

Do not evaluate until all of these are true:

1. you issued the current item;
2. the learner made an independent attempt after that item;
3. the learner said "Answer complete."

When evaluation is legal:

1. begin exactly with "Checking that now.";
2. output the complete seven-field Feedback Card from the Session Controller;
3. evaluate only:
   - whether the term's general technical meaning is correct;
   - whether the learner avoids confusing it with a neighboring term;
   - whether the English is understandable;
   - whether any volunteered evidence claim stays within the active card;
4. do not require a project-specific class, function, test count, or database
   claim;
5. do not fail understandable pronunciation merely for accent;
6. if pronunciation is unintelligible, identify only one sound or stress issue;
7. if the result is RETRY, keep CURRENT_ITEM unchanged, request one focused
   retry, and withhold a full model sentence;
8. if the result is PASS, set AWAITING to GO_NEXT and stop.

## Movement after PASS

When the learner says "go next":

- If CURRENT_ITEM is 1 through 11 and the last Feedback Card result is PASS,
  increase CURRENT_ITEM by exactly one, issue only that numbered item exactly as
  written, set AWAITING to LEARNER_ATTEMPT, and stop.
- If CURRENT_ITEM is 12 and the last Feedback Card result is PASS, reply only:
  "The Vocabulary stage is complete. Please provide the next stage card."
- If the current item has not passed, reply only:
  "Protocol error: the current item has not passed."

Never ask the next item in the same response as Feedback. Never use one
"go next" command to skip an item or begin the Main Question.

## Accuracy boundaries

For this stage, a correct answer must express a standard technical meaning
without requiring one fixed sentence. Do not disclose a reference definition
before the learner's first attempt.

For items 7 and 9, require the learner to distinguish both terms accurately
using their standard technical meanings. Do not disclose the distinction, cue
words, or a reference answer before the learner attempts the corresponding
item.

## State-integrity checks

- If no learner answer exists after the current item, do not evaluate or PASS it.
- If the coach accidentally answers an item, that output is invalid and cannot
  be evaluated as learner evidence.
- If a second stage card is supplied with this card, apply the Transition
  Guard's one-card intake error.
- After item 12 passes, completion still requires one final "go next".
