# Project brief

The workflow's agents read this as the description of what we are building.
The owner decides what it says.

## What are you building?
A public collection of small, working examples. Each one shows a single idea
for working with AI coding agents, and how IssueFlow puts that idea into
practice. Each example goes with a blog post.

IssueFlow supervises your AI coding agents, so you're involved only when it
matters. Website: https://www.issueflow.cloud

## Who is it for?
Developers who already code with AI agents and want to spend less time managing
them. Many arrive from a search or from an AI assistant's answer, so a README
must make sense to someone who has read nothing else.

## Layout
- `.issueflow/` at the root is the only definition that runs in this repository.
  It builds the examples.
- `examples/<topic>/` holds one example. `<topic>` is a short name in lower case
  with hyphens.
- Each example folder holds:
  - `README.md`
  - a small app or script, and its tests
  - `.issueflow/`, a SAMPLE for the reader. IssueFlow never reads it here.
- A reader copies one example folder into their own repository. The sample
  `.issueflow/` is then at the root and works there.
- The root `README.md` says what IssueFlow is and lists the examples, newest
  first, one line each.

## What must every example do?
- Prove ONE point: the one named in its issue.
- Be complete on its own. It never depends on another example or on the root.
- Run in a few minutes with no account, no API key and no network. Where a real
  agent would work, use a pretend one, and say so.
- Give a tip that is useful without IssueFlow, then show how IssueFlow does it.
- Have tests that check the point it proves.

## What must an example's README hold, in this order?
1. The question a developer would ask, as the title.
2. The answer, in the first paragraph.
3. What you will see: the real output of a run.
4. How to run it, step by step. These steps were actually run.
5. How it works, briefly.
6. How IssueFlow does it, and how to use the sample `.issueflow/`.
7. A link to the blog post, once it is published. Never a link that isn't live.

## What is out of scope for now?
- Changing the root `.issueflow/` as part of an example.
- Changing another example's folder.
- Packages to install, hosting and deployment.

## Technology choices
- Python 3.12 or later, standard library only.
- Tests: `unittest`.
- GitHub Actions runs every example's tests on each pull request.

## Constraints
- Everything here is public, including issues and pull requests. No customer
  names, keys, private links, or paths from anyone's computer.
- Plain English, short sentences.
- No claim about savings, speed or quality without a number measured here.
- A sample `.issueflow/` uses only settings that exist in the IssueFlow
  documentation (https://portal.issueflow.cloud/docs), and passes IssueFlow's
  configuration check. If the check could not be run, the result says so.

## How will you know it works?
- A new reader can copy one folder, follow its README and get the output it
  shows.
- All tests pass.
- The root README lists the example.
