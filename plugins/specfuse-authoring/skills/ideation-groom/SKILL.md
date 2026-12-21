---
name: ideation-groom
description: "Periodically triage the whole initiative ideation backlog -- surfacing ideas whose specs are authored and awaiting a mint decision, parking stale ones, and flagging internal dupes, items overtaken by minted work, under-shaped entries, bundle drift, undated feature starts, orphaned dossiers, unscored `ready` ideas, undeclared themes and estimates under an older criteria revision; shows the ranking grouped by track and theme. The backlog analog of the PM's roadmap-sync: report-first, read-mostly (orchestrator registries/roadmap read-only), writing only the backlog index and the generated BACKLOG_RANKED.md, never deleting a row or dossier."
---

<!--
Copyright 2026 Specfuse Contributors
Licensed under the Apache License, Version 2.0. See LICENSE.
-->

# Specs agent — ideation-groom skill (v0.4)

> **Model B (docs/naming-convention.md).** Periodic triage of the initiative
> ideation backlog. The backlog analog of the PM's `roadmap-sync`: keeps the
> pre-intake list honest and surfaces what's ready to mint. Read-mostly; it writes
> `docs/product/INITIATIVE_BACKLOG.md` and regenerates `docs/product/BACKLOG_RANKED.md`
> through `specfuse authoring rank`.

When this file and the specs agent role config disagree, **the role config
wins and this file is wrong.** Raise an escalation rather than reconciling silently.

## Purpose

Walk the whole backlog and produce a triage report: which items are ready to mint,
which are stale, which duplicate each other or already-minted initiatives, and which
should be `parked` or `dropped`. On accept, apply the low-risk hygiene fixes
(reprioritize order, merge obvious dupes, park stale items). Surfacing mint-ready items
for `initiative-intake` is the skill's highest-value output.

## Scope

In scope:

- Reading every backlog item + the orchestrator `roadmap.md` and `features/INIT-*.md`
  (to detect items overtaken by already-minted work).
- Reporting the triage classes below.
- Showing the ranking grouped by track, then theme, when the project scores.
- Regenerating `docs/product/BACKLOG_RANKED.md` with `specfuse authoring rank`. That
  file is generated and never hand-edited, so refreshing it is not a judgment call.
- On accept: reordering by priority, flipping stale items to `parked`, recording
  `dropped` decisions with a one-line why, and fixing unambiguous bundle-drift.

Out of scope:

- **Publishing or un-publishing an idea** — `ideation-publish` owns that, and it asks first. Groom reports drift between a dossier and its issue; it never opens, closes or edits one.
- **Minting / intake** — mint-ready items are *surfaced*, not minted. Graduation is the
  human running the `initiative-intake` skill.
- **Shaping an item** — that is the `ideation-shape` skill;
  groom points at it for under-shaped items, doesn't do the shaping.
- **Estimating or changing a score**, and editing `criteria.md` or the priorities
  files. Groom flags estimates; `ideation-shape` makes them; the product owner owns
  the criteria and the weights.
- **Computing scores itself.** The ranking comes from `specfuse authoring rank`, so
  the report and the file always agree.
- **Touching the orchestrator repo** — registries and roadmap are read-only here.
- **Deleting an item.** `dropped` keeps the row + reason so it isn't re-proposed.

## Triage classes

| Class | Condition | Resolution |
|-------|-----------|------------|
| **ready-to-mint** | item state `specified`; or `ready` with no `graduated_to` (the dossier-only path, `initiative-intake` §"Two sources") | surface prominently; recommend `/initiative-intake`. A `ready` item **with** `graduated_to` is not here: its specs are still being authored |
| **stale** | `idea`/`shaping`, untouched a long while, no momentum. The age is measured from `state_changed` (§1, "Ages") | recommend `parked` (auto on accept) |
| **published/state drift** | the dossier carries an `issue:` URL and the issue disagrees with it — closed while the row says `shaping`, a status label edited by hand, an idea moved on the board | report only; a human decides which is right. **The file is authoritative for state**, so the usual fix is to re-mirror — but a human closing the issue often *meant* it, and silently reopening it would be the tool overruling the person. |
| **`specified` and aging** | specs authored and a manifest published, and nobody has minted | report only — a human decides. The two readings are *the implementation is not wanted* (record `delivered`) and *it is stalled*. This signal is unambiguous **because** `specified` is a waypoint and never a terminus; a state that could mean both would need a heuristic to tell them apart. |
| **dupe-internal** | two ideas describe the same initiative | recommend they **bundle** (set lead `bundles:`) or merge — route to `/ideation-shape` |
| **overtaken** | idea overlaps an already-minted `INIT-` (roadmap/registry) | recommend `dropped` with a link to the INIT |
| **under-shaped** | `ready` box checked but dossier thin/unsupported | revert to `shaping`; point at `/ideation-shape` |
| **bundle-drift** | dossier `bundles:`/`bundled_into:` inconsistent (lead missing a follower, follower points at non-lead, states out of step) | report; fix the row/frontmatter mismatch on accept |
| **start-undated** | dossier has `graduated_to` set and `started` missing or `null` | report only; a human sets it. The date is the day that feature started, from wherever the project's loop records it (a restart keeps the first date). Leave it `null` and say so where no record exists — never guess one |
| **orphan-dossier** | dossier file with no index row, or row with no dossier | report; do **not** delete — needs human/`ideation-capture` |
| **unsorted** | rows not in priority order | reorder on accept |
| **unscored-ready** | the project scores (`scoring/criteria.md` exists) and a `ready` or `specified` idea (a bundle's lead, never a follower) has no `scores` | report; route to `/ideation-shape` |
| **estimate-outdated** | an idea's `scores.criteria_revision` is older than `criteria.md`'s `revision:`, or missing | report with both revisions; route to `/ideation-shape` to re-estimate. The old numbers still rank until then |
| **undeclared theme/track** | a dossier's `theme` (or `track`) is not one of the ids in `<orchestrator>/project/themes.yml` (`tracks.yml`), or is not kebab-case | report only; the remedy is either to fix the dossier (`/ideation-shape`) or to declare the value in the orchestration repo, which groom never writes. The orchestrator rejects an undeclared value at mint |
| **track/theme drift** | the index has no Track/Theme columns, or a row's Track/Theme differs from its dossier | fix the index on accept; the dossier is authoritative |
| **minted-upstream** | the orchestration repo has an `INIT-` whose `specs_authored_by` equals the dossier's `graduated_to`, or whose `specs_source` equals its `handoff`, and the dossier is not `minted` (minted by `receive-handoff`, which cannot write this repo) | on accept, set the lead and its followers to `minted`, `minted_init` to that `INIT-`, and `state_changed` to the `timestamp` of its `initiative_created` event in `events/INIT-YYYY-NNNN.jsonl`; mirror the rows |
| **state-undated** | `state_changed` missing or `null` (a dossier from before kit 0.38.0) | report as **one line** with the count and ids, not per item; ages for these fall back (§1, "Ages"). Never fill the field with a guessed time |
| **scoring-invalid** | `specfuse authoring rank` rejects an input (a score outside 1–10, a partial block, a bad weight) | report the command's message, which names the file; route the dossier to `/ideation-shape`, the weights to the product owner |

## Inputs

1. `docs/product/INITIATIVE_BACKLOG.md` (index) + `docs/product/backlog/*.md` (dossiers).
2. Orchestrator `roadmap.md` + `features/INIT-*.md` (read-only, for overtaken/dupe checks).
3. `docs/product/scoring/criteria.md` (`revision:`) and `docs/product/scoring/priorities/`
   — whether the project scores, and under which revision and quarter.
4. `<orchestrator>/project/tracks.yml` and `themes.yml` (read-only, for the membership
   check). `<orchestrator>` resolves as in `prepare-handoff` §"Resolving the
   orchestration repo"; absent files accept any kebab-case value.

## Procedure

### 1. Gather

State intent: "I will groom the initiative backlog (N ideas)." **Start from
`specfuse authoring status --json`** (pass `--orchestrator` when the orchestration repo
was given explicitly). It is read only, and it is the same report coordinators read
(`docs/coordinator-contract.md`). Take from it, without re-deriving them:

- the funnel, and each in-flight idea's `since` / `since_source` / `age_days`;
- its open `blocking_questions` and `readiness` done/total;
- its `decision_owed`: `mint` is the `ready-to-mint` list, `park` names the `stale`
  candidates (whether each really is stale stays your judgment), `answer` names the
  ideas held by a blocking question;
- `initiatives` (whether the orchestration repo resolved), and `problems`, each of
  which the report carries.

If the command is missing (a kit older than 0.38.0), say so and read the dossiers by
hand as below. Then read what the judgment classes need and the report does not
carry: every index row, every dossier's `bundles`/`bundled_into`, `graduated_to`/`started`,
and the orchestrator roadmap/registries.

**Ages.** An idea's age in its state is `status`'s `since`: its `state_changed`, which
every skill that changes `state` rewrites, or an estimate when that is missing (the
newest `Decision log` date, then the dossier's last commit). Say when an age is an
estimate, from `since_source`. Times in the JSON are UTC; **show every time in the
reader's local time zone**, with the age (`shaping since 3 Dec 2026, 09:14 — 16 days`),
and a `decision_log` estimate as a date only.

> **When the orchestrator is not reachable, degrade — do not stop.** Those reads
> are read-only, and only one triage class depends on them: `overtaken` (idea
> overlaps already-minted work). If they cannot be resolved, grade every other
> class normally, report `overtaken` and `minted-upstream` as *not assessed — orchestrator registries
> unreachable*, and carry that line into the report so a human reads the gap
> rather than inferring a clean backlog. Every write this skill makes is to
> `docs/product/INITIATIVE_BACKLOG.md` and the dossiers in this repo, so none of them
> are blocked by the absence.

When the orchestration repo does not resolve, `undeclared theme/track` is *not
assessed* in the same way, and the report says so.

### 2. Rank

Skip this step, saying so in one line, when the project has no
`docs/product/scoring/priorities/YYYY-QN.yml` (it does not rank its backlog yet).

Otherwise run `specfuse authoring rank`. It reads only the dossiers and the scoring
files and is deterministic, so this is a refresh, not a decision: report whether
`BACKLOG_RANKED.md` changed. If it exits non-zero, nothing was written; carry its
message into the `scoring-invalid` class and continue with the other classes.

Present the ranking from the file, **grouped by track, then theme**, each group in
rank order with its score; ideas without a track or theme form their own group
last (`— no track —`, `— no theme —`). The ranks stay global: a group shows where its
ideas sit in the whole backlog, not a re-ranking within the group. Below the groups,
list the file's "Not scored" section. Name the period and the weights from the
file's header, so a reader knows which quarter's priorities produced the order.

Themes are a lens, not an input: never reorder a group to favor a theme.

### 3. Classify and report

Sort every item into the triage table. Produce the report first — the human sees
what will change, and which items are ready to mint, before any write.

### 4. Apply hygiene on accept

Reorder by priority, flip stale → `parked`, record `dropped` with its one-line
reason, record `minted-upstream` mints, fix unambiguous `bundle-drift` (row/frontmatter mismatch), and fix
`track/theme drift` (add the Track and Theme columns after State when missing; copy
each dossier's values, `—` when unset). Leave `ready-to-mint`, `dupe-internal`
(bundling is `ideation-shape`'s call), `overtaken`, `under-shaped`, `start-undated`,
`orphan-dossier`, `unscored-ready`, `estimate-outdated`, `undeclared theme/track`,
`state-undated` and `scoring-invalid` for the human / sibling skill. **Every `state`
this step writes also rewrites `state_changed`** to the current UTC time, quoted
(`date -u +%Y-%m-%dT%H:%M:%SZ`), except a `minted-upstream` mint, which takes the event's
time; the same holds when the human asks you to record `delivered`. A `parked` or `dropped` flip changes
what `rank` includes, so rerun it after those writes. Preserve the
header, table integrity, dossier files, and Notes. **Never delete a row or dossier.**

### 5. Result

Emit the RESULT block. `status: complete` = report delivered and accepted hygiene
applied. Lead the report with the `ready-to-mint` list — that is the backlog's
purpose realized — then the grouped ranking.

## Version

**v0.4.** Eighteen triage classes. v0.4 builds its mechanical classes on
`specfuse authoring status --json`, ages ideas from `state_changed` and shows times
in local time, and adds `minted-upstream` and `state-undated` (the hub's status-contract
brief; `docs/coordinator-contract.md`). v0.3 adds the grouped ranking and five classes
for themes and scoring — `unscored-ready`, `estimate-outdated`, `undeclared
theme/track`, `track/theme drift`, `scoring-invalid` (authoring#215, decision
`docs/decision-backlog-themes-and-scoring.md`). v0.2 added `start-undated`
(authoring#161), and `ready-to-mint` no longer counts a `ready` idea whose specs a
feature is still authoring. How long is *stale* stays a judgment; how long an idea has
been in its state no longer is.
