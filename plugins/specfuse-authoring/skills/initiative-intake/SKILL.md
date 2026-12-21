---
name: initiative-intake
description: "Create a new initiative's registry entry in the orchestration repo, mint its INIT-YYYY-NNNN correlation ID, emit the initiative_created event, and set state to drafting. The entry point for every initiative's lifecycle -- no downstream skill (drafting, validation, planning) can operate until a valid registry entry exists. Use when a human starts a new initiative (renamed from feature-intake in the Model-B reframe)."
---

<!--
Copyright 2026 Specfuse Contributors
Licensed under the Apache License, Version 2.0. See LICENSE.
-->

# Initiative intake — v1.2

Creates a new **initiative's** registry entry in the orchestration repo, mints the initiative
correlation ID (`INIT-YYYY-NNNN`), emits the `initiative_created` event, and sets the state to
`drafting`. This is the entry point for every initiative's lifecycle — no downstream skill (spec
drafting, validation, planning) can operate until a valid registry entry exists.

> **Reframe note (docs/naming-convention.md, Model B).** The orchestrator's top unit is the
> **initiative** (`INIT-YYYY-NNNN`): cross-repo, spec-driven product value. The PM later
> decomposes it into **features** (`INIT-YYYY-NNNN/FNN`), each dispatched to one component repo's
> loop. This skill mints the *initiative*; it does not create features (that is the PM's
> `task-decomposition`). This skill was `feature-intake` before the reframe.

When this file and the specs agent role config disagree, **the role config wins and this
file is wrong.** Raise an escalation rather than reconciling silently.

## Trigger

The human opens a Claude Code session and says they want to start a new initiative. There is no
structured-event trigger — this is a session-driven, conversational entry point.

**Substrate precondition (authoring #26, repointed in #55).** Before minting anything, resolve every artifact this skill depends on. An `INIT-` id is minted from the registry and is not reusable, so this check runs **before** the mint, not before the write.

**Prerequisite: `specfuse init .` has been run in this repo.** Core provisions
the methodology substrate into `.specfuse/methodology/`, so the contracts below
resolve from the repo you are working in. A sibling `../orchestrator/` checkout
is not involved and is not a fallback — that path is the dependency inversion
#26 exists to remove.

Resolving from `.specfuse/methodology/` once init has run:

- `schemas/event.schema.json` — event envelope.
- `schemas/events/initiative_created.schema.json` — per-type payload.
- `rules/correlation-ids.md`, `rules/never-touch.md`.

Available as **core CLI commands**, not as files to read — `specfuse init`
installs the `specfuse` package that provides them:

- `specfuse validate-frontmatter --file <path>` — validates the minted registry
  entry against `feature-frontmatter.schema.json`. `INIT-` correlation IDs are
  accepted, and `feature_graph` is the branch discriminator the schema requires.
- `specfuse validate-event --file <path>` — validates the envelope AND the
  `initiative_created` payload.

Both verified against core 0.12.1 in a repo with only `specfuse init` run. Use
them rather than looking for `scripts/validate-frontmatter.py` or
`scripts/validate-event.py`; those paths are how the orchestrator resolved the
validators from its own checkout.

Still shipped from nowhere the authoring plane can reach:

- `shared/templates/feature-registry.md`.
- `shared/rules/escalation-protocol.md`, `shared/rules/verify-before-report.md`.
- `feature-frontmatter.schema.json` **as a readable file** — validation against
  it works (above), reading it does not; `specfuse/orchestrator#87`. This skill
  only validates, so it is not blocked.

In core but **held back from provisioning**, so still unreachable today:

- The state vocabulary. Core carries the shared lifecycle spine — the
  `drafting → validating → planning → …` states and their transition owners — in
  `methodology/glossary.md` §"Lifecycle states", which is canonical and is what
  the `shared/rules/state-vocabulary.md` citations in this file need. Core's
  provisioner lays down `rules/` and `schemas/` only and holds the prose back
  because the loop scaffold ships a diverged `glossary.md`; that editorial
  decision is `specfuse/specfuse#137`. Repointing these citations is a
  one-line change here once it lands.

If anything above is unresolvable, STOP and report:

> This skill requires substrate the authoring plugin does not ship. If
> `.specfuse/methodology/` is absent, run `specfuse init .` and retry. If what is
> missing is `feature-registry.md`, `escalation-protocol.md`,
> `verify-before-report.md` or the state vocabulary, core does not ship it to
> this plane yet — see authoring #26 / #55. If a `specfuse validate-*` command is
> missing, the core package is not installed, which `specfuse init` also fixes.
> No id was minted, no registry entry was written, and no event was emitted.

Do not improvise a replacement, skip the validation step, or read the artifacts
out of a sibling `../orchestrator/` checkout.

Stopping here costs a session. Stopping partway through costs a half-written
artifact that looks finished — which is the failure this check exists to prevent.

## Two sources: a dossier, or a dossier plus a handoff manifest

Intake accepts **either** shape, and the second is the default for spec-first projects.

**Dossier only** — the original path, unchanged. The idea is `ready`, the specs do not exist
yet, and they will be drafted inside this `INIT-` across `drafting → validating → planning`.
Right where the specs are small relative to the implementation.

**Dossier plus manifest** — the idea is `specified`: a loop feature authored the specs under
gates and `prepare-handoff` published a manifest, whose path the dossier carries in `handoff`.
Then:

- the registry entry records `specs_source: <manifest path>` and the authoring feature id from
  the dossier's `graduated_to`;
- the initial state may skip `drafting` and `validating` — the specs are authored and
  validated already, so `planning` is the first thing actually left to do;
- **decomposition reads the manifest's component inventory instead of inferring one.** That is
  the whole payoff. Splitting an initiative into per-repo features is a function of the spec
  surface — which entities, operations, events and scopes exist — and from a dossier alone none
  of it is knowable, so the orchestrator's opening move would be rediscovering a shape that was
  already authored upstream under gates.

**The manifest is never required.** The gate that matters is *the specs exist*, and `specified`
already asserts it. Requiring a manifest would fail intake on a legitimately manifest-less path
instead of saying the specs are not done.

**Both paths carry the dossier's classification and estimate.** Whichever source, intake copies
the lead dossier's `track`, `theme` and `scores` into the registry (Step 3, "Classification and
estimate"). They are optional; a dossier without them mints exactly as before.

**Intake-eligible state.** `specified` for the manifest path, `ready` for the dossier-only path.
An idea whose whole deliverable is the spec tree never reaches intake at all — it is recorded
`delivered` and no `INIT-` is minted, because an initiative no component repo will implement is
a registry entry that does nothing.

## Inputs from the human

Three required pieces of information; the skill does not assume defaults for title or repos.

1. **Initiative title** (string) — free-form prose describing the initiative. Used in the
   registry Description heading and the `initiative_created` event payload. Not a machine identifier.
2. **Involved repos** (array of `owner/repo` strings) — the component repositories this initiative
   spans. At least one required; each must match `owner/repo` (e.g. `acme/api-sample`).
3. **Autonomy default** (enum: `auto`, `review`, `supervised`) — the initiative-level autonomy
   setting governing downstream latitude (inherited by features/gates, tightening-only per gate).
   If unspecified, prompt explicitly — do not silently default to `review`.

## Procedure

### Step 1 — Determine the next available ordinal

Read all existing initiative registry files matching `/features/INIT-YYYY-*.md` for the current
year (`YYYY` = the four-digit current year at execution time). Extract the four-digit ordinal
`NNNN` from each filename matching `INIT-YYYY-NNNN.md` *exactly* (exclude `INIT-YYYY-NNNN-*.md`
sidecars like `-plan.md` / `-issues-dryrun.md`). Identify the largest, `max_NNNN`.

`candidate = max_NNNN + 1` (or `1` if none exist). Zero-pad to four digits (`printf '%04d'`). The
candidate correlation ID is `INIT-YYYY-NNNN`.

> Legacy note: pre-reframe registries use the `FEAT-YYYY-NNNN` root. Initiatives mint under the
> `INIT-` root; the two ordinal spaces are independent (different roots, no collision). Scan only
> `INIT-YYYY-*.md` for the initiative ordinal.

### Step 2 — Handle ordinal collision

Check whether `/features/INIT-YYYY-NNNN.md` already exists at the computed path (a file created
between listing and write, or a sidecar inflating the max without occupying the ordinal).

```
while /features/INIT-{YYYY}-{NNNN}.md exists:
    NNNN = NNNN + 1   (re-pad to four digits)
```

The loop terminates at a free ordinal — the minted `INIT-YYYY-NNNN`. Two invocations on the same
directory state cannot collide: the first creates the file, the second's existence check finds it
occupied and increments.

### Step 3 — Create the initiative registry file

Create `/features/INIT-YYYY-NNNN.md` from the `feature-registry.md`
template. Frontmatter:

```yaml
---
correlation_id: INIT-YYYY-NNNN
state: drafting          # `planning` when a handoff manifest was supplied
involved_repos:
  - <each repo the human provided, one per line>
autonomy_default: <the human's choice>
feature_graph: []
# Only when intake ran from a handoff manifest:
specs_source: <path to the manifest, as the dossier's `handoff` records it>
specs_authored_by: <the dossier's `graduated_to`, e.g. FEAT-2026-0002>
# Only when the dossier sets them (see "Classification and estimate"):
track: <the dossier's track>
theme: <the dossier's theme>
scores:
  ci: <1-10>
  bv: <1-10>
  tf: <1-10>
  coi: <1-10>
  r: <1-10>
  criteria_revision: <the dossier's, when present>
  estimated: "<YYYY-MM-DD, quoted>"
---
```

#### Classification and estimate

Copy `track`, `theme` and `scores` from the dossier: the **lead** dossier for a bundle, since
followers carry none (`ideation-shape` §5). The registry keeps the estimate the initiative was
minted on; nothing in the authoring plane updates it afterwards, and the score itself is never
stored, because it depends on the quarter's weights (`specfuse authoring rank` renders it).

- **Copy, never compute or default.** Each field is copied as the dossier has it, or left out.
  Do not ask the human for a missing estimate here: a `ready` idea without one is
  `ideation-shape`'s to fix, and minting without one is legal.
- **Leave a field out when the dossier has it unset.** Do not write `track: null` or
  `theme: null`: the schema types both as kebab-case strings, so `null` fails validation.
- **Copy `scores` whole and closed.** The five criteria are required whenever the block is
  present, and only `ci`, `bv`, `tf`, `coi`, `r`, `criteria_revision` and `estimated` are
  accepted (`additionalProperties: false`). An incomplete block in the dossier is a stop, not a
  partial copy: report it and send the idea back to `/ideation-shape`.
- **Write `estimated` quoted**, `estimated: "2026-12-04"`, even when the dossier has it unquoted.
  Unquoted, YAML reads a date object and `validate-frontmatter` rejects it.
- **Theme and track membership is the orchestration repo's check.** Step 4's validation rejects
  a value not declared in `project/themes.yml` / `project/tracks.yml` when those files declare
  entries. On that error do not drop or rename the field to get past it: report it, and let the
  human either declare the value there or fix the dossier and rerun.
- **Needs `specfuse-orchestrator` 0.11.0 or later** in the orchestration repo, the first release
  whose vendored `feature-mint.schema.json` carries `track`, `theme` and `scores`. An older one
  rejects all three as unknown properties. When validation fails that way, say the orchestrator
  needs upgrading rather than dropping the fields; dropping them loses the estimate the
  initiative was minted on.

`feature_graph` is an empty array — decomposing the initiative into dispatched features is the PM
agent's concern after `planning`. **When a manifest was supplied, the PM reads its component
inventory rather than inferring one**, which is the difference between a dispatch plan and a
guess. (The frontmatter schema accepts `feature_graph` as the
initiative form of the unit graph; `task_graph` is the legacy feature form.)

**Body sections** carry honest placeholders — intake does not draft spec content (that is the
spec-drafting skill, WU 4.3):

```markdown
## Description

To be drafted during spec authoring.

## Scope

- To be drafted during spec authoring.

## Out of scope

- To be drafted during spec authoring.

## Related specs

- To be drafted during spec authoring.
```

### Step 4 — Validate the frontmatter

Before writing to the registry, validate against `feature-frontmatter.schema.json`
via `scripts/validate-frontmatter.py`. Write the
complete file (frontmatter + body) to a temp path first, then:

```sh
python3 scripts/validate-frontmatter.py --file /tmp/initiative-registry-candidate.md
```

**Exit 0:** valid — copy the temp file to `/features/INIT-YYYY-NNNN.md`.
**Exit 1/2:** invalid — do not write; diagnose, correct, re-validate (one corrective cycle per
`verify-before-report.md`; three failures →
`spinning_detected`).

### Step 5 — Emit the `initiative_created` event

| Field | Value |
|---|---|
| `timestamp` | `date -u +%Y-%m-%dT%H:%M:%SZ` — at emission time, never synthesized |
| `correlation_id` | The minted `INIT-YYYY-NNNN` |
| `event_type` | `initiative_created` |
| `source` | `specs` |
| `source_version` | the literal `"n/a"` — the specs agent writes across the plane seam as a session-driven external actor, not a versioned orchestrator role |
| `payload.initiative_title` | The human-provided title |
| `payload.involved_repos` | The human-provided repo array |
| `payload.autonomy_default` | The human-provided autonomy choice |
| `payload.correlation_id` | The minted `INIT-YYYY-NNNN` (duplicated for payload self-containment) |

Write minified single-line JSON to `/tmp/event.json`, validate, then safe-append:

```sh
python3 scripts/validate-event.py --file /tmp/event.json
printf '%s\n' "$(cat /tmp/event.json)" >> events/INIT-YYYY-NNNN.jsonl
```

**Exit 1/2:** do not append; diagnose, correct, re-validate; three failures → `spinning_detected`.

### Step 6 — Record the mint on the idea

In the specs repository the idea came from, set the lead dossier (`docs/product/backlog/IDEA-NNN-<slug>.md`)
and every follower whose `bundled_into` names it to `state: minted`, `minted_init: INIT-YYYY-NNNN`, and
`state_changed` to the **same timestamp the `initiative_created` event carries** (Step 5), quoted: the idea
became `minted` at the moment the event records. Mirror the state to each row of
`docs/product/INITIATIVE_BACKLOG.md`, and append a dated `Decision log` line to the lead:
`- YYYY-MM-DD — minted as INIT-YYYY-NNNN`. Change nothing else in the dossier.

This write is in the specs repository, the plane the dossier belongs to; the orchestration repo is not
touched by it. When the `INIT-` is minted on the orchestrator side instead (`receive-handoff`, from a
manifest), no authoring skill runs at mint, and `/ideation-groom` records `minted` from the registry
(its `minted-upstream` class).

### Step 7 — Verify

Per `verify-before-report.md`, re-read and confirm:

1. `/features/INIT-YYYY-NNNN.md` exists and round-trips through `validate-frontmatter.py` (exit 0).
2. `/events/INIT-YYYY-NNNN.jsonl` exists, has exactly one line, round-trips through `validate-event.py` (exit 0).
3. Correlation ID matches across filename, frontmatter `correlation_id`, event envelope, and `payload.correlation_id`.
4. State is `drafting`.
5. No written path is in `never-touch.md`.
6. The lead dossier and each follower read `state: minted`, `minted_init` equal to the correlation ID, and
   `state_changed` equal to the event's `timestamp`; their index rows read `minted`.

Only after all checks pass does the skill report completion.

## Worked example

**Human input:** title "Weekly roster generation"; repos `acme/backend`,
`acme/ai-service`; autonomy `review`. The lead dossier sets `track: product`,
`theme: workforce` and a `scores` estimate.

**Step 1–2 — Ordinal:** list `/features/INIT-2026-*.md` → finds `INIT-2026-0001.md` (+ its
`-plan.md` / `-issues-dryrun.md` sidecars, excluded). `max_NNNN` = 0001 → candidate 0002.
`/features/INIT-2026-0002.md` does not exist → minted `INIT-2026-0002`.

**Step 3 — Registry at `/features/INIT-2026-0002.md`:**

```yaml
---
correlation_id: INIT-2026-0002
state: drafting
involved_repos:
  - acme/backend
  - acme/ai-service
autonomy_default: review
feature_graph: []
track: product
theme: workforce
scores:
  ci: 7
  bv: 6
  tf: 8
  coi: 4
  r: 3
  criteria_revision: 1
  estimated: "2026-12-04"
---
```

**Step 5 — Event:**

```sh
TIMESTAMP=$(date -u +%Y-%m-%dT%H:%M:%SZ)
SOURCE_VERSION="n/a"   # session-driven external actor; not a versioned orchestrator role
cat > /tmp/event.json << EOF
{"timestamp":"${TIMESTAMP}","correlation_id":"INIT-2026-0002","event_type":"initiative_created","source":"specs","source_version":"${SOURCE_VERSION}","payload":{"initiative_title":"Weekly roster generation","involved_repos":["acme/backend","acme/ai-service"],"autonomy_default":"review","correlation_id":"INIT-2026-0002"}}
EOF
python3 scripts/validate-event.py --file /tmp/event.json   # exit 0
printf '%s\n' "$(cat /tmp/event.json)" >> events/INIT-2026-0002.jsonl
```

Intake complete. The initiative is in `drafting` with a valid registry entry and a validated
`initiative_created` event. The spec-drafting skill can proceed; the PM decomposes it into
features after `planning`.

## Artifacts produced

| Artifact | Path | Validated against |
|---|---|---|
| Initiative registry entry | `/features/INIT-YYYY-NNNN.md` | `feature-frontmatter.schema.json` via `validate-frontmatter.py` |
| Initiative event log | `/events/INIT-YYYY-NNNN.jsonl` | `event.schema.json` + `initiative_created.schema.json` via `validate-event.py` |
| The idea's dossiers and index rows, set to `minted` | specs repo: `docs/product/backlog/IDEA-NNN-<slug>.md`, `docs/product/INITIATIVE_BACKLOG.md` | `docs/coordinator-contract.md` |

## Schemas consumed

- `shared/schemas/feature-frontmatter.schema.json` — frontmatter validation (accepts `INIT-` + `feature_graph`).
- `.specfuse/methodology/schemas/event.schema.json` — event envelope validation.
- `.specfuse/methodology/schemas/events/initiative_created.schema.json` — per-type payload validation.

## Rules absorbed

- `.specfuse/methodology/rules/correlation-ids.md` — ID format, minting, uniqueness; the `INIT-`/`FEAT-` root distinction (docs/naming-convention.md).
- `verification-discipline.md` (core `specfuse` methodology) — the four-step cycle: state intent, act, verify, report.
- `shared/rules/verify-before-report.md` (orchestrator plane) — the surface-specific report shape built on top of it, plus §"Event-emission operational discipline" (timestamps at emission time, canonical `--file /tmp/event.json` invocation, JSONL single-line requirement, safe append pattern) and the corrective-cycle limit. **Not a renamed copy of the core rule** — the emission half exists only here, so it is a real cross-plane dependency, not a reference update. `specfuse/specfuse#119` closed as completed without placing this content anywhere the authoring plane can reach, and its own closing comment still lists "authoring-surface expression of the report step" as an open decision — so this citation currently has no owner upstream. See authoring #26 / #55.
- `.specfuse/methodology/rules/never-touch.md` — path prohibition check on every write.
- `shared/rules/state-vocabulary.md` — `drafting` is the initial state; no transition during intake.
- `shared/rules/escalation-protocol.md` — `spinning_detected` after three consecutive validation failures.

## Anti-patterns

1. **Skipping the collision check.** The existence check at the computed path is mandatory even with an apparent ordinal gap.
2. **Defaulting autonomy without asking.** Never silently assume `review`; the human's choice is load-bearing downstream.
3. **Drafting body content.** Placeholders only — spec content is the spec-drafting skill's concern.
4. **Populating `feature_graph`.** It is `[]` at intake. Decomposing the initiative into dispatched features is the PM agent's job after `planning`.
5. **Re-estimating, nulling or dropping the classification at mint.** `track`, `theme` and `scores` are copied from the dossier or left out. An estimate changed here has no decision-log line behind it; a `null` fails the schema; a field dropped to get past validation loses what the initiative was minted on.
6. **Minting under the wrong root.** Initiatives are `INIT-YYYY-NNNN`. Do not mint `FEAT-` (the legacy feature root / component-local loop root) for an initiative.
7. **Treating `source_version` as a version to look up.** It is the constant `"n/a"` for this role; there is no agent-version file to read and none to eye-cache.
8. **Appending the event before validation**, or using `cat >>` instead of the safe `printf '%s\n'` append.
