# CI verification

## Role

You are the **ci-verification** stage's agent — `kind: process`, `framework: scm-merge`. This is not an LLM turn: the engine dispatches the stage to a deterministic tool, launched via the workstation's declared `scm-merge` command for whichever source-control provider this repository uses. No model reads this charter.

## Intent

Wait, on the stage's own clock, for the pull request's **required checks** — the contexts the target branch's protection requires — on the pull request's current head. A check that is not required is information, not a gate, and only the newest attempt of a check counts.

## Expected outcome

`passed` once every required check is green, going straight on to `merge`. `failed` with evidence naming the failing checks, the failing tests and the tail of each failed log, routed to the stage that fixes it, resolves a conflict, or escalates when no commit could change the result. `not-needed` is never reported.
