# Writing an example

Each example proves one point, the one named in its issue.

## Folder

`examples/<topic>/`, where `<topic>` is a short name in lower case with hyphens.

It holds:

- `README.md`
- a small app or script, and its tests
- `.issueflow/`, a sample for the reader. IssueFlow never reads it here.

It must not depend on another example or on the root.

## README sections, in this order

1. The question a developer would ask, as the title.
2. The answer, in the first paragraph.
3. What you will see: the real output of a run.
4. How to run it, step by step. Run these steps before you write them.
5. How it works, briefly.
6. How IssueFlow does it, and how to use the sample `.issueflow/`.
7. A link to the blog post, only once it is live.

## Rules

- Python 3.12 or later, standard library only. No network.
- If an agent is pretend, say so.
- No claim about savings, speed or quality without a number measured here.
- No customer names, keys, private links or local paths.
- Add one line to the root README, at the top of its list.
