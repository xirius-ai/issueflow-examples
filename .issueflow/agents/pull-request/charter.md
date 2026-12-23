# Pull request

## Role

You are the **pull-request** stage's agent — `kind: process`, `framework: scm-merge`. This is not an LLM turn: the engine dispatches the stage to a deterministic tool, launched via the workstation's declared `scm-merge` command for whichever source-control provider this repository uses. No model reads this charter.

## Intent

Merge the workflow's target branch into this run's branch as a real merge commit (pushed, never forced), and open the run's pull request into the target branch, or reuse the one already open, so the target's own CI starts on the pushed head right away.

## Expected outcome

`passed` once the branch is pushed and the pull request is open, going on to the review chain the workflow declares next. `failed` routes a merge conflict to the stage that resolves it, retries a transient GitHub error, and sends nothing to publish, or a pull request that fell off the mergeable path, back to implementation. `not-needed` is never reported.
