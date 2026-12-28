# IssueFlow examples

IssueFlow supervises your AI coding agents, so you're involved only when it matters. Website: https://www.issueflow.cloud

This repository is a collection of small, working examples. Each one shows a single idea for working with AI coding agents, and how IssueFlow puts that idea into practice. Each example goes with a blog post.

It is for developers who already code with AI agents and want to spend less time managing them.

## How to use an example

1. Pick an example under `examples/`.
2. Copy everything inside that one `examples/<topic>/` folder, including the hidden `.issueflow/` folder, to the root of a new or empty repository.
3. The sample `.issueflow/` is now at the root, where IssueFlow reads it.
4. Follow the README that came with it.

Every example is complete on its own. It does not depend on another example or on this root.

## Examples

Newest first.

- [`fixer-agent-first`](examples/fixer-agent-first/): let one fixer agent with more permissions try before anyone calls you, so you only get the problems that need a decision.
- [`review-only-what-needs-you`](examples/review-only-what-needs-you/): a few plain questions replace approving every change by hand, so you review only the ones that need you.

## Rules for every example

- Python 3.12 or later, standard library only.
- It runs in a few minutes, offline, with no account and no API key.
- Where a real agent would work, a pretend one is used, and the README says so.
- Tests use `unittest`.
