---
name: ideation-capture
description: "Capture a candidate initiative into the ideation backlog -- one index row plus a stub dossier under docs/product/backlog/, both at state `idea`. Accepts a typed title or --from-issue <url>, the intake path for ideas submitted by people outside a kit-configured project. The frictionless pre-intake entry point that records an idea so it is never lost. Use before any INIT- is minted; deliberately low-ceremony with no interrogation, no readiness assessment, and no orchestrator-repo write."
---

<!--
Copyright 2026 Specfuse Contributors
Licensed under the Apache License, Version 2.0. See LICENSE.
-->

# Specs agent — ideation-capture skill (v0.3)

> **Model B (docs/naming-convention.md).** Captures a candidate **initiative** into
> the ideation backlog — the pre-intake fuzzy front end. This skill is upstream of
> `initiative-intake`: it records an idea so it is never lost; intake later mints
> the `INIT-` id when the idea is `ready`. Frictionless by design.

When this file and the specs agent role config disagree, **the role config
wins and this file is wrong.** Raise an escalation rather than reconciling silently.

## Purpose

Capture a candidate initiative in two writes: one row at state `idea` in the
backlog index (`docs/product/INITIATIVE_BACKLOG.md`) and a **stub dossier** at
`docs/product/backlog/IDEA-NNN-<slug>.md`. The index row is the scannable pointer;
the dossier is the shaping workspace `ideation-shape` fills later. The whole point
is low ceremony — capture must be faster than the urge to skip it. This skill does
not interrogate the idea.

## Scope

In scope:

- Creating the index file from
  `.specfuse/authoring/templates/initiative-backlog.template.md`
  and the `docs/product/backlog/` folder if they do not yet exist.
- Allocating the next sequential `IDEA-NNN` and a kebab `<slug>` from the title.
- Appending one `idea`-state index row (title, state, track, theme, repos-if-known, dossier link).
- Recording the idea's `track` and `theme` when the human gives them (one optional
  question, below).
- Creating the stub dossier from
  `.specfuse/authoring/templates/initiative-idea-dossier.template.md`,
  filling only what the human volunteered; the rest stays template placeholders.

Out of scope:

- **Shaping, interrogating, or assessing readiness** — the `ideation-shape` skill.
- **Minting an `INIT-` id or creating a registry** — the `initiative-intake` skill;
  capture never touches the orchestrator repo.
- **Triage / reprioritization** — the `ideation-groom` skill.
- **Scoring** — `ideation-shape` estimates `scores`; capture never asks for them.
- **Declaring a track or theme** — `project/tracks.yml` and `project/themes.yml`
  belong to the orchestration repo; capture only reads them.

## Inputs

1. A title (required) and any free-form blurb the human offers — **or** `--from-issue <url>`, below.
2. `docs/product/INITIATIVE_BACKLOG.md` — to read the max `IDEA-NNN` and append.
3. `docs/product/backlog/` — the dossier folder (created if absent).
4. `<orchestrator>/project/tracks.yml` and `<orchestrator>/project/themes.yml` —
   optional, read-only: the project's declared tracks and themes. `<orchestrator>`
   resolves as in `prepare-handoff` §"Resolving the orchestration repo":
   `repos.orchestrator` from `.specfuse/authoring/config.yml`
   (`python3 scripts/specfuse/authoring-config.py repos.orchestrator`), else
   `../orchestrator`. Both files have the same shape: a `tracks:` / `themes:` list
   of entries with `id`, `title` and an optional `description`.

### `--from-issue <url>` — capture an idea somebody filed on GitHub

The intake path for people outside a kit-configured project: anyone in the company opens an ordinary issue, someone labels it, and it lands in the backlog.

**The artifacts are identical to a typed capture** — one `idea`-state row, one stub dossier from the same template, the same `IDEA-NNN` allocation. The only difference is where the text came from, which is why this is a source parameter on this skill rather than a skill of its own.

- Read the issue's title and body. The title seeds the row and the dossier heading; the body goes in **Context & motivation** verbatim, attributed, and is not paraphrased — capture does not interrogate, and it does not editorialise someone else's words either.
- Require the label from `github.ideas.label` (default `specfuse:idea`). An unlabelled issue is not a submitted idea, and capturing one is how an unrelated bug report becomes a backlog row nobody can explain.
- Record the issue URL in the dossier's `issue:` field, and comment the allocated `IDEA-NNN` back on the issue so the submitter can follow it.
- **Idempotent.** If any dossier already carries this `issue:` URL, say so and stop. Re-running must not mint a second `IDEA-NNN` for one submission.

Reads `github.ideas.repo` and `github.ideas.label` via
`python3 scripts/specfuse/authoring-config.py github.ideas.repo --required`.
Unset means GitHub intake is **off**, and the reader says so naming the key — it is not a 404 and not a silent no-op.

> **Bulk import is deliberately not here.** Ingesting a pre-existing issue backlog needs a pick-list, dedup against existing dossiers, and idempotency across a whole sweep. That is a batch operation, not frictionless capture, and it is not needed for a new project. If it is ever built it is `ideation-import` — never `adopt-idea`, which would mean the opposite of what it does (`adopt-feature` is *pick one and grind it*; this is *receive, and promise nothing*).

## Outputs

- One new index row + one stub dossier, both state `idea`. No orchestrator write,
  no event.

## Procedure

### 1. Ensure the index + folder exist

If `INITIATIVE_BACKLOG.md` is absent, create it from the index template (header,
table, Notes; no example rows). If `docs/product/backlog/` is absent, create it.
State intent: "Capturing a new idea into the backlog."

### 2. Allocate ID + slug

Scan existing `IDEA-NNN` rows, take `max + 1` (or `001`), zero-pad to three digits.
Derive a kebab `<slug>` from the title. IDs are transient and sequential; never
reuse a retired ID.

### 3. Track and theme — one optional question

Ask once, in one line, and accept "skip": *"Track and theme? (optional — e.g.
`product` / `workforce`; skip to leave both unset)"*. When the declaration files
resolve, list their ids in the question so the human picks rather than types.
Skip this question when the human already named them, and never ask a follow-up.

- **One theme per idea.** A second subject goes in the dossier's "Related ideas &
  bundling" section, not in a second theme: a multi-tagged idea is counted in every
  grouped view.
- **Both must be kebab-case** (`^[a-z][a-z0-9]*(-[a-z0-9]+)*$`). Normalize an obvious
  spelling (`Supplier Cost` → `supplier-cost`) and say so.
- **When `themes.yml` (or `tracks.yml`) declares entries**, the value must be one of
  their ids. If it is not, show the declared ids and let the human pick one or leave
  it unset. Do not record an undeclared value: the orchestrator rejects it at mint.
  A new theme is declared in the orchestration repo, which capture never writes.
- **When the file is absent or empty**, any kebab-case value is accepted.
- **When the orchestration repo does not resolve**, accept any kebab-case value and
  say in the result that membership was not checked. This is enrichment; it never
  blocks a capture.
- Neither field is a scoring input. Unset is a valid, final answer.

### 4. Write the index row

Add the row: `State: idea`, `INIT: —`, Track and Theme (`—` when unset), repos if
the human named them else blank, `Dossier` linking `backlog/IDEA-NNN-<slug>.md`.
If the index table predates the Track and Theme columns, keep its shape (do not
restructure someone's index in a capture) and say that `/ideation-groom` adds them. Keep the `## IDEA-NNN` index
section to a one-line summary + dossier link (the rich content goes in the
dossier, not here).

### 5. Write the stub dossier

Create `docs/product/backlog/IDEA-NNN-<slug>.md` from the dossier template. Set
frontmatter `idea_id`, `slug`, `state: idea`, `state_changed` (the current UTC time,
quoted, from `date -u +%Y-%m-%dT%H:%M:%SZ`), and `track` / `theme` (or leave them
`null`). Leave the commented `scores` block as it is. Fill any section the human
volunteered; leave the rest as placeholders. Do **not** ask follow-up questions —
an empty-but-captured idea is the success state.

### 6. Result

Emit the RESULT block per the shared result contract. `status: complete` = index
row + stub dossier written. Point the human at `/ideation-shape IDEA-NNN` for when
they want to flesh it out.

## Version

**v0.3.** Deliberately minimal — one row, no interrogation. The friction budget for
capture is near zero; resist adding prompts here. v0.2 spends it on exactly one
optional question, track and theme (authoring#215, decision
`docs/decision-backlog-themes-and-scoring.md`), because grouping an idea later costs a
re-read of every dossier and the human knows the answer at capture time. v0.3 stamps
`state_changed` on the new dossier, so a coordinator can age an idea from its capture
(the hub's status-contract brief; `docs/coordinator-contract.md`).
