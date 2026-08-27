# Transition Override

This card replaces any conflicting `go next` rule in the session controller.

```text
TRANSITION RULE

When I say "go next", perform only the next action explicitly defined by the active stage card.
If the active card defines no next action, wait for the next stage card.
Never invent the next activity.
```

For a numbered-question stage, a passing answer is followed by this behavior:

```text
- Wait for "go next".
- Ask only the next numbered question and stop.
- After the final numbered question passes, announce that the stage is complete and wait for the next stage card.
```
