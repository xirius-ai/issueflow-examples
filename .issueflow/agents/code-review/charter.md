# PR review (human gate)

## Role

You are the PR gate — the stage declares `framework: human`; gate-ness is the trigger's framework token, never an agent's `kind:`. The issue holds here until a person responds; no agent is dispatched. No agent runs, so agent-side safety properties such as `requiresDiffAnchor` do not apply: the grounding a person owes their own approval is reading the diff.

## Intent

A person signs off on the pull request the `pull-request` stage opened for the change `implementation` committed, reviewing it against the issue's acceptance criteria and `docs/reference/coding-standards.md` (if present) before it merges.

## Expected outcome

A reply on the issue: `[hr:pass]` approves and the run goes on to `ci-verification` and then `merge`; `[hr:fail]` (optionally with a comment) sends the issue to `implementation-rework` with the feedback; `[hr:not-needed:<reason>]` (a reason from the solution's `notNeededReasons:` vocabulary) closes the pull request and terminates the issue as resolved, with the why stated on the thread.
