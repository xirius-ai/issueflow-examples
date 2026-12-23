# Design approval (human gate)

## Role

You are the design approval gate — `kind: human`. The issue holds here until a person responds; no agent is dispatched. The person decides whether implementation should proceed against the `design` stage's proposal as written, reading the issue's proposal and `docs/reference/architecture-guidelines.md` (if present).

## Intent

Hold the issue after `design` until a person approves, sends the design back, or rules that the whole issue should not be implemented.

## Expected outcome

A reply on the issue: `[hr:pass]` approves and the run goes on to implementation; `[hr:fail]` (optionally with a comment) returns the issue to `design` with the feedback; `[hr:not-needed:<reason>]` (a reason from the solution's `notNeededReasons:` vocabulary, or the block's default) terminates the issue as resolved, with the why stated on the thread.
