# How do I stop approving button tweaks and review only the changes that need me?

Write down a few plain questions that decide whether a person must look, and have an agent answer them for every design. If every answer is no, the change goes straight through. If any answer is yes, or an answer is missing or unclear, the change comes to you. This example shows that rule working on two design notes, with no account, no API key and no network.

IssueFlow supervises your AI coding agents, so you're involved only when it matters. Website: https://www.issueflow.cloud

**The agent in this example is pretend.** Its answers are prepared in files, so you can run the demo anywhere. You can still use the same questions with a real agent: see [the prompt](#use-it-with-your-own-agent).

## What you will see

Two design notes: one renames a button, the other changes a billing table. Three questions are asked of each. This is the real output of `python review_gate.py`:

```text
change-billing-table: needs you
  pays: Does it change what I pay? yes (Invoice totals are recomputed, so what a customer is charged can change.)  <-- needs you
  interaction: Does it change how users interact with the product? no (No screen or control changes. Only the numbers shown on an invoice can differ.)
  security: Does it touch security? no (No access rules change. The table holds amounts, not credentials.)
  Triggered by: pays (answered yes)

rename-button: continues
  pays: Does it change what I pay? no (Only a label changes. No price, plan or charge is involved.)
  interaction: Does it change how users interact with the product? no (The button keeps its position and behaviour. Only its text changes.)
  security: Does it touch security? no (No login, permission, secret or personal data is involved.)
```

The button change continues. The billing change comes back as "needs you", with the answer that triggered it.

## How to run it

You need Python 3.12 or later. Nothing to install.

1. Copy everything in this folder, including the hidden `.issueflow/` folder, into a new directory and open a terminal there.
2. Run the demo:

   ```text
   python review_gate.py
   ```

3. Check one note only:

   ```text
   python review_gate.py --note rename-button
   ```

4. Run the tests:

   ```text
   python -m unittest
   ```

   They should end with `OK`.

5. Change something and run again. No code changes are needed:
   - Edit a question in `questions.json`, or add one. A note with no answer to the new question will stop, because a missing answer goes to a person.
   - Add a design note as `notes/<name>.md` and its answers as `answers/<name>.json`.
   - Change an answer to `"yes"` in `answers/rename-button.json` and watch the button change come to you.

## How it works

- `questions.json` is the list of questions. Each has an `id` and the question text.
- `notes/` holds the design notes. They are only shown to the reader. The demo does not read them.
- `answers/<name>.json` holds the pretend agent's answers for the note with the same name. Each answer is `yes` or `no`, with a short reason.
- `review_gate.py` applies one rule to each note:
  - Every question answered `no`: the change **continues**.
  - Any `yes`: the change **needs you**, and the output names the question and the reason.
  - A question with no answer, or an answer that is not a clear `yes` or `no`: the change **needs you**. So does a note with no answers file, or one that cannot be read. When in doubt, a person looks.
  - An answer for a question that is not in `questions.json` is ignored, with a warning. It never lowers the bar.

The tests in `test_review_gate.py` check that all `no` continues, that any `yes` stops, that a missing or unclear answer stops, and that adding a question or a note needs no code change.

This example only decides whether a person must look at a design. It does not skip other steps, such as tests or a security review.

## Use it with your own agent

Paste [`prompt.md`](prompt.md) into your coding agent together with a design note. It asks the same three questions and replies in the format `answers/<name>.json` expects. Save the reply as `answers/<name>.json`, save the note as `notes/<name>.md`, and run `python review_gate.py --note <name>`.

## How IssueFlow does it

IssueFlow calls this a **Judgement**. You write the questions once. An agent answers them after the step you choose. Your rules on the answers decide whether the work comes to you or goes on.

The sample `.issueflow/` in this folder is a small workflow with a Judgement step after design:

1. `triage` checks the issue is clear.
2. `design` writes the design note.
3. `design-judgement` asks the three questions about that design. If `pays`, `interaction` and `security` are all `no`, the work goes straight to `implementation`.
4. Otherwise it goes to `design-approval`, where a person approves, sends it back or stops it. A missing answer, or one below the confidence floor of 0.7, never makes the rule true, so it takes this route too.

The questions live in `solution.yaml` under `judgement:`. The rule lives in `workflow.yaml` under the `design-judgement` step. The Judgement step is built in, so the sample has no `.issueflow/agents/judgement/` folder and must not get one.

Differences from the Python demo:

- In the sample, a new question must also be added to the rule in `workflow.yaml`. In the Python demo adding a question needs no other change.
- In the sample, a real agent answers the questions about the real design. Here the answers are prepared.
- The sample stops at `implementation`. A real project adds its own pull request, review and merge steps.

To use the sample:

1. Copy the contents of this folder, including `.issueflow/`, to the root of a new or empty repository. The sample `.issueflow/` is then at the root, where IssueFlow reads it.
2. Edit `.issueflow/repo.yaml` and the `id`, `slug` and `name` in `solution.yaml` and `workflow.yaml` to your own.
3. Keep the `defaults:` section in `solution.yaml`. It sets a framework and a complexity. Without a default complexity no agent step can choose a model, so your first issue would never start.

The settings follow the IssueFlow reference for [`judgement:`](https://portal.issueflow.cloud/api/product-docs/content/reference/config) and [Judgement steps](https://portal.issueflow.cloud/api/product-docs/content/reference/workflow). **Not checked here:** this exact sample folder has not been run through IssueFlow's configuration check. The same Judgement settings passed that check in the owner's own repository. Run the check on your copy before you rely on it.
