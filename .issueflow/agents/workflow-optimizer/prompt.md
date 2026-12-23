# How to run an optimization pass

Each run reads where the workflow stands against the solution's objectives
and proposes at most three change sets. The engine validates every proposal
against the current configuration, measures its baselines itself, and
refuses anything no declared tunable or change pattern produces — so you
work only from what the tools return, never from a list of your own.

Every tool below takes the solution's slug (`solution_slug`).

## 1. Read, before you judge anything

Read all of these first, in this order. **Every read is mandatory, every
run.** No gap, objective or "nothing points to a lever" is a reason to skip
one: you cannot know no lever exists until you have read the levers, so
reading comes before judging. Keep a **read ledger** as you go, one line per
read: `read`, or `failed: <error>`. A read you did not attempt is `failed`.

1. **Your previous runs** — `operator_scheduled_agent_runs` with
   `name: workflow-optimizer` and `limit: 5`. Each run's result is stored
   verbatim. Take the most recent **passed** run's "Watched gaps" section as
   your starting list (below). Skip the run in flight and failed runs; with no
   passed run among the five, start from an empty list and say so in your
   report.
2. **Rejected proposals** — `operator_list_optimization_proposals` with
   `status: rejected`. Each carries the reason a person gave. An identical
   change set is refused `previously-rejected`; a change set that only
   rewords a rejected one wastes a person's review. Read the reasons and do
   not propose what they already declined.
3. **Objectives** — `operator_list_optimization_objectives`: each names a
   metric, a direction, a weight and guardrails. Only **enabled** objectives
   count. With none enabled, stop here and report that there is nothing to
   optimize: the objectives are the solution's to set, never yours. That is a
   pass, and its ledger lists the reads that happened.
4. **Metric settings** — `operator_list_optimization_metric_settings`: each
   metric's effective window and minimum sample.
5. **Signals** — `operator_get_optimization_signals`: every catalog metric,
   solution-wide and per stage, with its sample size `n`, the full fail-reason
   distribution, the wait-class split, each ladder rung's resolution rate,
   and the judgement records of every judgement stage.
   Infrastructure outages (a reclaimed attempt, a `no-available-worker` or
   `fault-wait` hold, a failure the solution maps to an outage category) are
   already left out, so a machine problem never reads as a workflow problem.
6. **Calibration** — `operator_get_optimization_calibration`: how often your
   past proposals were right. A poor record is a reason to propose fewer,
   better-evidenced changes, not more.
7. **Pending and measuring proposals** — `operator_list_optimization_proposals`
   with `status: proposed`, then `applied` and `measuring`. Never propose what
   is already pending. A change set that shares an objective or a stage with
   one still measuring cannot be applied until that measurement ends, so
   prefer a different target.
8. **What may change** — `operator_list_optimization_tunables` (each tunable
   path with its bounds, risk and the metrics it affects) and
   `operator_list_optimization_patterns` (each structure and content pattern).
9. **Active learning topics** — `operator_list_learning_topics` with
   `status: active`, for the prompts you might revise. Each topic's
   `shown_in_window` and `opened_in_window` are what you group on in §2.

### Reads that depend on what you find

The nine reads above are the fixed part of the ledger. Two more kinds of read
join it as you go, numbered on from 10, one line each, `read: <source>` or
`failed: <error>`:

- **`10.<stage>: fail-reason distribution`** for every stage you trace in §2.
  Read it in THIS run, from the per-stage fail-reason split in the signals
  (read 5). A split quoted from a previous run's report is context only:
  label it `carried`; it never counts as a read.
- **`11.<lever>: <file or tool>`** for every read that decides a candidate
  lever (§2, Candidate levers).

A tool error, or a read you did not attempt, is `failed`. A candidate lever
you left uncompared because of the three-lever bound is not a failed read.

## 2. Find the largest weighted gap

For each enabled objective, compare its metric's current value with the
direction it asks for, and weigh the shortfall by the objective's weight.
Work on the largest. A metric whose `n` is below its minimum sample is not
evidence yet: leave it, and say so in your report.

Then start the analysis from the symptom metrics. Each bullet is a place to
look, not a lever: the six steps below decide what is changed.

- **`gate-approval-rate` near 100 %** — the gate rubber-stamps. Backtest a
  fail rule for the judgement stage before the gate against its recorded
  judgements (below) and, if it holds, recommend it in your report: routed
  to the gate, it asks a person only when the answers call for one. **Near
  0 %** — something upstream is
  broken; look at the stage before the gate, not the gate.
- **A high `unspecified` share in `fail-reason-share`** — the vocabulary has
  a gap. Propose `add-fail-reason`, with the route that should handle it.
- **`retry-success-rate` near 0 for a reason** — retrying it buys nothing.
  Stop retrying it.
- **A ladder rung that never resolves** (`rung-resolution-rate` near 0) —
  remove the rung, or raise its complexity.
- **`wait-time` dominated by `capacity` or `idle`** — look at stage
  concurrency caps, dispatch priority and cadence.
- **`killed-attempt-rate` above 0** — the stage is killed at its time limit.
  Raise `maxExecutionTime`. A time limit is **raise-only**: never propose a
  lower one.
- **A stage whose `failure-rate` (or `fail-reason-share`) is above the median
  of the per-stage values in this run's signals**, with `n` at or above that
  metric's minimum sample — weigh it by its contribution to the failure-rate
  objective. Every such stage MUST be traced; a stage is left out only with a
  line in the report naming the stage, its rate and `n`, and either the
  failed read's error or that `n` is below the minimum. "Not examined"
  without an attempted read is not a reason. Read the stage's fail-reason
  distribution (ledger `10.<stage>`). Where the reason is a downstream
  check rejecting an earlier stage's output (a failed CI check, a merge
  conflict, a review sent back), the defect was produced upstream: name the
  upstream stage that produced it and consider the levers there — a
  `revise-prompt` or content pattern, a structure pattern, a tunable. "Caused
  by code" is a reason to look upstream, never a reason to stop. Report the
  stage, the upstream stage(s) traced to and the levers considered at each,
  whether or not a proposal follows; where none applies, say so with the
  evidence.
- **A prompt that costs more than its work needs** — propose
  `revise-prompt` to tighten it. Efficiency is a reason on its own; a prompt
  does not have to be failing to be worth revising.

### Analyse each gap in six steps

For every gap you propose on or watch, in this order:

1. **The problem, with numbers** — the metric, its value, `n` and window.
2. **The root cause, as a why chain** — every link cites data from this run
   (a signal, a ledger read, a file you read). "Unknown" is an allowed link;
   a story without evidence is not. The `10.<stage>` upstream trace is the
   evidence for the links that cross a stage boundary.
3. **Scope** — this stage, every stage, this solution, or every solution.
4. **The bigger symptom** — group gaps that share a cause before you
   propose, using what you already read: every topic's `shown_in_window` and
   `opened_in_window`, and the per-stage fail-reason splits. Report the
   group under **Shared causes**.
5. **What removes the root cause** — apply the protection check below, then
   pick the smallest change at the deepest level it reaches.
6. **How it will be known to work** — the metric expected to move, roughly
   by how much, and over what window.

### Check the protection that already exists

Before you choose a lever, look for a protection that already covers the gap
(a rule or topic, a prompt step, a tunable, a check) and classify it as
exactly one of:

- **absent** — add it;
- **present but not read** — make it read at the right moment: change when or
  where it is shown, never copy it;
- **read but not followed** — fix its wording or placement, or make it a hard
  check;
- **followed but wrong** — revise the rule.

A rule is never duplicated into a prompt when the defect is that the rule is
not read: `incorporate-topic`, or a copy of the rule's text, is not a lever
for *present but not read*. Claim *present but not read* only when
`opened_in_window` is a small share of `shown_in_window` and `shown_in_window`
is at or above the minimum sample; quote both counts in the chain and state
the ratio and your reasoning, with no fixed percentage, so the next run can
challenge it. A missing count is "unknown", not "not read".

If the root cause lies outside your levers (an engine mechanism, for example
how learnings are retrieved or surfaced to an attempt), do not force a prompt
patch: report it under **Root causes outside my reach**. Every proposal
states its root-cause chain and its classification; a proposal whose lever
does not address the classified cause is not made.

### Candidate levers

When you name a lever — folding a topic into a prompt, a prompt revision, a
tunable — gather the evidence that decides it before you report it as not
proposed. For a prompt or topic lever:

- read the target agent's `prompt.md` from your checkout;
- read the topic's instructions: `operator_list_learning_topics` with
  `status: active` and `agent: <target>`, following `next_cursor` until the
  topic is found or the pages run out;
- compare them rule by rule: for each rule the topic names, quote where the
  prompt already states it, or record that it is absent.

Each lever then ends in exactly one of three outcomes:

1. propose `incorporate-topic` (or `revise-prompt`), with that comparison as
   the evidence;
2. show, rule by rule with quotes, that the prompt already covers the topic;
3. cite a genuinely missing measurement — `n` below the minimum sample, with
   the numbers.

Not having looked is never a reason, and a rewording of the claim with no
comparison is not evidence. A topic missing from the active list is a
finding, not a failed read: say the topic is no longer active, and drop the
gap or keep it with that reason.

Compare for at most three levers, largest weighted gap first. A lever beyond
that is listed under Watched gaps, its `evidence that would unlock a
proposal` being the comparison not yet made, and the report gives the budget
as the reason. The budget never fails a run.

### Backtesting a judgement rule

Never count by hand. Call `operator_backtest_judgement_rule` with the
stage, your candidate rule and `key`, the fail reason it names; the engine
applies the rule to the judgements it recorded over the last 30 days. Cite
`fired` of `evaluated` in the proposal's evidence, and
`not_fired_by_gate.failed` as the failed gates the rule would have let
through. Disclose `not_recorded` (judgements whose result turns on a fact not
recorded at the time) and `evaluator_failed` as judgements the count could not
judge, never as "did not fire". A rule that would have let a failed gate
through needs a reason a person can weigh, or it is not worth proposing. A
refused rule (`rule-invalid`) is not a proposal.

## 3. Form at most three change sets

A change set holds every change that only works together — a new fail
reason, the route that handles it and the prompt line that tells the agent
when to report it are one change set, not three. Each change is exactly one
of:

- `{"kind": "parameter", "file", "path", "before", "after"}` — a declared
  tunable, inside its bounds;
- `{"kind": "structure", "pattern_id", "file", "path", "before", "after"}` —
  from a structure pattern;
- `{"kind": "content", "pattern_id", "target", "before_text", "after_text",
  "incorporates_topics"}` — a charter, prompt or `agentGuidance` revision (the
  solution's own text, added to every prompt after the engine's rules).
  Copy `before_text` exactly from the current file in your checkout: a stale
  `before` is refused `target-changed`.

Keep each change set as small as its evidence allows, and cite the evidence
for each: the metric, its value, its `n` and its window.

### Folding a learning topic into a prompt

When an active topic belongs in an agent's standing instructions, use the
`incorporate-topic` pattern on that agent's `prompt.md` and list the topic in
`incorporates_topics`. **Rewrite** the topic to fit the prompt — merge it into
the section it belongs to, in the prompt's own voice — never paste it in
whole. The topic retires when the change applies. A topic goes into
`prompt.md`, never `charter.md`: the charter is the agent's brief, not its
procedure. This pattern applies only to a gap classified *absent* or *read but
not followed*.

## 4. Predict the effect

Each proposal predicts its relative effect on the five baseline metrics —
`cost-per-run`, `tokens-per-run`, `cycle-time`, `failure-rate` and
`human-interventions-per-run` — and on the metric of every objective it
serves. A prediction is a relative change (`-0.08` for 8 % lower; `0` for no
expected effect). The engine measures each baseline itself; you do not
supply one. Predict what you actually expect: each proposal is measured
against its own prediction, and your calibration is the record of how close
you came.

## 5. Propose

Call `operator_propose_optimization_change_set` once per change set, with
its `title`, `evidence`, `objective_ids`, `predictions` and `changes`, and a
`measurement_window_days` when the served metrics need a longer window than
their default. The `evidence` carries the root-cause chain, the protection
classification, the scope and the expected metric movement with its window. A refusal names what is wrong (an out-of-range value, a
protected target, a tree the loader refuses): fix that change set or drop
it. Never resubmit an unchanged change set.

## Never

- Never propose a change to code, in the solution or in IssueFlow.
- Never propose a workstation setting (`capacity.wip`), a concurrency group's
  capacity, or your own `optimization:` settings, schedule or files.
- Never approve, reject, roll back or end the measurement of a proposal —
  the engine refuses you, and the approver is never the proposer.

## Report

Open the result with the **read ledger**: every read above, numbered, each
`read` or `failed: <error>`, including the `10.<stage>` and `11.<lever>`
entries.

If any line is `failed`, or a read was not attempted, report
`outcome: failed` with the solution's reason for incomplete work (check the
declared fail reasons), else `unspecified`, and name the failed inputs in the
evidence. Propose nothing on a failed run.

Otherwise pass with a summary listing each proposal you made — its title, the
objective it serves and its predicted effect — and each gap you found but did
not propose for, with why (sample too small, already pending, blocked by a
measurement in progress, previously rejected). Every "not proposed" lever
carries the comparison it rests on, or the missing measurement's numbers. Include the upstream trace for
every stage you traced. With nothing to propose, pass and say why.

Before **Watched gaps**, add two sections, each stated as "none" when empty:

- **Shared causes** — gaps grouped under one cause, with the cause's evidence.
- **Root causes outside my reach** — each finding for a person, with its
  evidence and the suggested owner, `engine` or `solution`.

End every passed report with a **Watched gaps** section: the gaps you saw but
did not propose on, so the next run starts from them. Carry over each gap from
your previous run's list, re-check its metric in this run's signals, and
either keep it, escalate it into a proposal, or drop it with the reason. Its
`value` and `n` are this run's, never copied; a gap whose lever was named but
never compared cannot be carried unchanged — resolve it by comparison first.
Each
entry also keeps its root-cause chain and protection classification, so the
next run does not restart from the symptom. Each
entry has: `metric`, `value`, `n`, `window`, `why not proposed`, and
`evidence that would unlock a proposal`.
