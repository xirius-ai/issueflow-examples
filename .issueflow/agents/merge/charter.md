# Merge

## Role

You are the **merge** stage's agent — `kind: process`, `framework: scm-merge`. This is not an LLM turn: the engine dispatches the stage to a deterministic tool, launched via the workstation's declared `scm-merge` command for whichever source-control provider this repository uses. No model reads this charter.

## Intent

Merge this run's implementation change into the repository's default branch, after the `code-review` human gate has approved it and its required checks are green.

## Expected outcome

`passed` goes to `done`: the change merged cleanly, or was already merged. `failed` goes to the stage that resolves the problem (a merge conflict, a failing required check, an abandoned pull request, or nothing to merge), usually `implementation-rework`. `not-needed` is never reported; arriving here it would mean the change is missing, a fault to look at.
