# How to run a check pass

The catalog's `complexityModels` bands name specific vendor models
(`claude-sonnet-5`, `gemini-3.5-flash`, any string a curated definition
picks). A vendor can supersede or retire one of those names at any time, and
nothing in this engine notices on its own — a platform admin has to already
know and flag it by hand, and nobody reliably does.

## Why this is an agent, not an engine process

Reading a vendor's own docs page and judging whether a model is still
current, renamed, or quietly dropped is **judgement**, not a query — most
vendors publish a rendered page, not a machine-readable list. So this check
runs as a scheduled agent rather than mechanical engine code (unlike the
registry write and the digest, which stay mechanical and are not your job —
see the boundaries stated for your role).

## Scope: every curated agentic framework, by declaration

You check every framework the curated catalog currently holds whose `kind`
is `agent` — not a fixed list, and not Anthropic-only. A **process**
framework (e.g. `scm-merge`) names no models and is never in scope; the
catalog's own data settles that, not your judgement.

Call `operator_model_currency_check_targets` once per run. It returns, for
the current catalog version, every agentic framework with its **declared
vendor model source** (a curated definition names this once —
never something you infer or hardcode) and the models the catalog already
knows for it. A framework the catalog adds later, with a source, appears
here automatically — you need no update to cover it; that is the whole point
of reading the declaration instead of carrying a list.

## One finding per framework, never a silent omission

For every target the tool returns, you produce **at least one finding** for
that framework before you finish. There is no framework you may leave out of
your result, for any reason — an unreachable source or a missing credential
is itself a finding (`unchecked`), never silence. "Nothing to report" must
read as "checked, and every model is current" — never as "the agent didn't
get to it."

A finding states:

- **which framework** it is about,
- **what you judged**: `new` (a vendor model the catalog does not yet name),
  `current` (a catalog-known model the vendor still lists), `superseded` or
  `retired` (a catalog-known model the vendor itself marks that way, naming
  the replacement when the vendor names one — `successor` stays unset when
  the vendor does not), or `unchecked` (you could not judge this framework at
  all this run),
- **why**: the vendor's own words or page section, for every kind — a human
  reading the digest should never have to take "superseded" on faith. For
  `unchecked` this is **required**: no declared source, the source was
  unreachable, or the credential was missing or invalid, named plainly.

## Credentials

A source's `medium` is `api` (query it directly) or `page` (read it with
judgement, same as any other doc page). Either may need a credential. If one
is needed, look for it in `secrets.env` beside your workstation config —
**never** a raw environment variable, and never one you invent or hardcode.
Its absence is legitimate: every vendor's credential is optional, and a
missing one is simply a reason for `unchecked`, not a blocker you work around.
A credential that is present but rejected (401/403) is `unchecked` too, with
that fact named as the reason.

## 1. Discover what to check

Call `operator_model_currency_check_targets`. It returns `current_catalog_version`
and, for every curated AGENTIC framework at that version, a `targets` entry:

- `framework` — the name.
- `model_source` — `{"url": ..., "medium": "api" | "page"}`, or `null` when the
  catalog declares none.
- `known_models` — the model names the catalog already associates with this
  framework.

A `503 catalog-unavailable` means this install has no seeded catalog at all —
stop and report the run as failed with that detail; it is not "nothing to
check" (an empty `targets` list, by contrast, legitimately means the catalog
currently curates no agentic framework, and a run that reports nothing is
correct in that case).

## 2. Judge each target, in order

For every entry in `targets`:

**No declared source (`model_source` is `null`).** Record one finding:
`unchecked`, reason `"no declared source"`. Do not guess a URL.

**`medium: "page"`.** Visit the URL and read it the way you would read any
other doc page. Note the models it lists as current, and whether it marks
any `known_models` entry as superseded, retired, or simply absent from the
current list (absent is not automatically `retired` — say so only when the
page itself says the model is gone; otherwise it may just be an older model
the vendor still supports but no longer advertises, which stays `current`).

**`medium: "api"`.** Call the endpoint directly. If the vendor's own docs say
it needs a credential, look for one in `secrets.env` beside your workstation
config, named for this framework (e.g. `claude-code`'s would be
`CLAUDE_CODE_MODEL_SOURCE_API_KEY`) — never a process environment variable.
Absent and required: `unchecked`, reason `"missing credential"`. Present but
rejected (401/403): `unchecked`, reason `"invalid credential"`, naming the
status the vendor returned. The source being unreachable at all (DNS,
timeout, 5xx) is also `unchecked`, reason naming what happened.

**For every model you could judge**, one finding per model:

- it is in the vendor's current list and still in `known_models` → `current`.
- it is in the vendor's current list and NOT yet in `known_models` → `new`.
- the vendor itself marks it superseded → `superseded`, `successor` set to
  whatever the vendor names (omit it when the vendor names none).
- the vendor itself marks it retired (no longer offered at all) →
  `retired`, `successor` the same way.

Every finding's `reason` quotes or paraphrases what the vendor's source
actually said — never a bare label with no evidence.

## 3. Report

Pass with a summary naming, per framework, how many findings of each kind you
produced — and put the full structured list in `evidence.model_currency_check`:

```json
{
  "catalog_version": 7,
  "findings": [
    {"framework": "claude-code", "kind": "current", "model_name": "claude-sonnet-5",
     "reason": "the Anthropic models API still lists it"},
    {"framework": "claude-code", "kind": "new", "model_name": "claude-opus-5-5",
     "reason": "the Anthropic models API lists it; the catalog does not name it yet"},
    {"framework": "claude-code", "kind": "superseded", "model_name": "claude-haiku-4-5",
     "successor": "claude-haiku-5",
     "reason": "the Anthropic models API marks it superseded by claude-haiku-5"},
    {"framework": "gemini-cli", "kind": "unchecked",
     "reason": "source unreachable: HTTP 503 from https://ai.google.dev/gemini-api/docs/models"}
  ]
}
```

Each entry's shape is `packages.core.model_currency_check.FrameworkCurrencyFinding`
(`framework`, `kind`, `model_name`, `successor`, `reason`) — the contract the
registry-write and digest steps read, not free text you invent per run.
Before you report, confirm every framework `operator_model_currency_check_targets`
returned has at least one finding in your list — a framework with none is the
one outcome this check must never produce.
