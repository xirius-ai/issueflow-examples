# How do I stop being my coding agent's middleman?

Keep your coding agents narrow, and put one fixer agent with a wider view and more permissions in front of you. When a worker agent gets stuck, the fixer tries first. You are called only for what the fixer cannot solve, such as a bill someone has to pay. This example shows that ladder on six sample problems, with no account, no API key and no network.

IssueFlow supervises your AI coding agents, so you're involved only when it matters. Website: https://www.issueflow.cloud

**The agents in this example are pretend.** There is no model call. Each role is a short list of permissions in a file, so you can run the demo anywhere.

## What you will see

Six problems go up a ladder of three roles: the worker, then the fixer, then you. Each problem stops at the first role that holds the permission it needs. This is the real output of `python escalation.py`:

```text
typo-in-error-message: solved by worker
  problem: An error message has a typo
  needs: code:edit

test-fails-after-rename: solved by worker
  problem: A test still uses the old function name
  needs: tests:run

config-file-is-read-only: solved by fixer
  problem: The agent may not write the build config
  needs: permission:write-config
  worker cannot: It holds only the permissions for its one issue.

missing-api-base-url: solved by fixer
  problem: The app needs API_BASE_URL and it is not set
  needs: setting:API_BASE_URL
  worker cannot: It holds only the permissions for its one issue.

cannot-install-package: solved by fixer
  problem: The agent may not install a package
  needs: permission:install-package
  worker cannot: It holds only the permissions for its one issue.

model-quota-used-up: solved by you
  problem: The monthly model quota is used up
  needs: payment:quota
  worker cannot: It holds only the permissions for its one issue.
  fixer cannot: It may change permissions and settings, but it may not spend money or make a business choice.
  stopped here because: no role holds this permission

6 problems. 1 reached you. Yours: model-quota-used-up.
```

Two problems stop at the worker. Three stop at the fixer. Only the quota reaches you.

## How to run it

You need Python 3.12 or later. Nothing to install.

1. Copy everything in this folder, including the hidden `.issueflow/` folder, into a new directory and open a terminal there.
2. Run the demo:

   ```text
   python escalation.py
   ```

3. Run the tests:

   ```text
   python -m unittest
   ```

   They should end with `OK`.

4. Change something and run again. No code changes are needed:
   - Add a problem to `problems.json`. Give it an `id`, a `title` and a `needs`, such as `setting:NEW_FLAG`.
   - Give the fixer one more permission in `roles.json`, such as `payment:quota`, and watch the quota stop reaching you.

## How it works

- `roles.json` is the ladder, in order. Each role has a `scope`, a list of permissions it `can` use, and a one-line reason it gives when it cannot. You are always the last step, so you are not in the file.
- `problems.json` is the list of problems. Each has an `id`, a `title` and a `needs`. A `needs` is a `kind:detail`, such as `permission:write-config` or `payment:quota`.
- `escalation.py` applies one rule to each problem:
  - The first role that holds the needed permission solves it. A permission `kind:*` covers every detail of that kind.
  - If no role holds it, it comes to you, and you are the end of the ladder.
  - A problem that is missing a `needs`, or whose `needs` is not `kind:detail`, comes to you. So does a new kind that no role lists. When in doubt, a person looks.

The tests in `test_escalation.py` check who solves each sample problem, that a problem reaches you only when the fixer cannot solve it, and that a worker problem never goes further. They also check that adding a problem, or widening the fixer, needs no code change.

What each role may do is your choice. The lists in `roles.json` are an example, not advice on which permissions to grant. The demo makes no claim about time or money saved.

## How IssueFlow does it

IssueFlow calls this an **escalation ladder**. When a run is blocked, the ladder is walked in order, and each step gets the run only if the step before it could not solve it. You set the steps. The last step must be a person.

The sample `.issueflow/` in this folder is a small workflow with a ladder:

1. `triage` checks the issue is clear.
2. `implementation` is the worker. If it cannot finish, it reports `failed`, and the route `failed: escalate` blocks the run.
3. The ladder in `solution.yaml` under `escalation:` takes the run. Level 1 is the `fixer` agent. Level 2 is the same agent on a stronger model, picked by its `complexity`. Level 3 is `framework: human`: you.

What the fixer may do is in `.issueflow/agents/fixer/permissions.yaml`. Change it to fit your project.

Differences from the Python demo:

- In the sample, the ladder is walked on a blocked run, not on a list of problems. A real agent decides whether it can clear the block.
- In the sample, the two agent steps share one charter and differ by model. The Python demo has a worker and a fixer with different permission lists.
- The sample stops at `implementation`. A real project adds its own pull request, review and merge steps.

To use the sample:

1. Copy the contents of this folder, including `.issueflow/`, to the root of a new or empty repository. The sample `.issueflow/` is then at the root, where IssueFlow reads it.
2. Edit `.issueflow/repo.yaml` and the `id`, `slug` and `name` in `solution.yaml` and `workflow.yaml` to your own.
3. Keep the `defaults:` section in `solution.yaml`. It sets a framework and a complexity. Without a default complexity no agent step can choose a model, so your first issue would never start.

The settings follow the IssueFlow reference for [`escalation:`](https://portal.issueflow.cloud/api/product-docs/content/reference/config) and [stage routes](https://portal.issueflow.cloud/api/product-docs/content/reference/workflow). **The sample has not been run through IssueFlow's configuration check.** That check runs on a pull request, and it could not be run here. The files do parse as YAML, and the settings were read against the reference. Run the check on your copy after you change it.
