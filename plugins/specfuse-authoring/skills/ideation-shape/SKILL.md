---
name: ideation-shape
description: "Interactively shape a captured backlog idea until its specs can be authored: fill its dossier, drive a four-point readiness checklist, and move it idea → shaping → ready, recording any decision to bundle several ideas into one initiative. Use between ideation-capture and spec authoring; evidence-led (infer from files first, ask last), ends at `ready`, offers to publish the idea to GitHub, and does not mint the INIT-."
---

<!--
Copyright 2026 Specfuse Contributors
Licensed under the Apache License, Version 2.0. See LICENSE.
-->

# Specs agent — ideation-shape skill (v0.3)

> **Model B (docs/naming-convention.md).** Shapes a captured backlog idea into an
> candidate **initiative** whose specs can be authored. Sits between `ideation-capture` (records
> the idea) and `initiative-intake` (mints the `INIT-`). Interactive and
> evidence-led; moves an item `idea → shaping → ready`.

When this file and the specs agent role config disagree, **the role config
wins and this file is wrong.** Raise an escalation rather than reconciling silently.

## Purpose

Take one backlog idea and, through a focused interactive session, fill its
**dossier** (`docs/product/backlog/IDEA-NNN-<slug>.md`) — Considerations,
References, Constraints, Affected domains/repos, Sizing/risk, Mint plan — and drive
its readiness checklist. When all four readiness boxes are checked and no blocking
question remains, flip the dossier (and its index row) to `ready` — the signal that
it is eligible for `initiative-intake`. This skill does **not** mint the INIT; it
makes the idea ready to be minted. It is also where the decision to **bundle**
several ideas into one initiative is made and recorded.

## Scope

In scope:

- Reading the idea's dossier + the product context that informs it (`docs/product/`,
  `docs/business/` domain narratives, existing specs under `/product/`, the
  orchestrator `roadmap.md` + registries for overlap/ordering).
- Asking the human a small, batched set of shaping questions — only those no
  readable file answers.
- Writing the dossier sections, the `Mint plan`, the `Decision log`, and the
  readiness checklist.
- **Scoring**: estimating the dossier's `scores` against the project's
  `docs/product/scoring/criteria.md` before `ready`, and logging every re-estimate.
- Setting or correcting `track` and `theme`, under the same rules as
  `ideation-capture` §3.
- **Bundling**: when several ideas are one initiative, designating a lead dossier,
  setting `bundles:` on it and `bundled_into:` on the followers, and keeping every
  bundled row's state in step.
- Flipping dossier `state:` (frontmatter) and the matching index row together:
  `shaping`, then `ready`.

Out of scope:

- **Minting the INIT / starting `drafting`** — that is `initiative-intake`, run by
  the human once the idea (or bundle) is `ready`. This skill ends at `ready`.
- **Drafting actual specs** (OpenAPI/AsyncAPI/Arazzo under `/product/`) — that is
  spec-drafting at `drafting`, after intake. Scope here stays coarse.
- **Decomposition into features** — the PM's job after `planning`.
- **Writing the criteria or the weights** — `criteria.md` and
  `scoring/priorities/*.yml` are the product owner's. This skill reads them and
  never edits them to make an estimate fit.
- **Computing or storing the score** — the score depends on the quarter's weights;
  `specfuse authoring rank` renders it. The dossier keeps only the five estimates.

## Inputs

1. The target `IDEA-NNN` (or several, when shaping a candidate bundle) — from the trigger.
2. `docs/product/backlog/IDEA-NNN-<slug>.md` — the dossier(s) to work.
3. `docs/product/INITIATIVE_BACKLOG.md` — the index row(s) to keep in step.
4. Product grounding: `docs/product/`, `docs/business/`, existing `/product/` specs,
   and the orchestrator `roadmap.md` + `features/INIT-*.md` (overlap / supersede /
   unblock relationships with already-minted work).
5. `docs/product/scoring/criteria.md` — what each criterion means for this project,
   its 1/5/10 anchors, the COI buckets, and its `revision:`. **Absent means the
   project has not adopted scoring**; see §5.
6. `<orchestrator>/project/tracks.yml` and `themes.yml` — optional, read-only, for the
   membership check (`ideation-capture` §Inputs says how `<orchestrator>` resolves).

## Procedure

### 1. Read and ground

State intent: "I will shape `IDEA-NNN` toward intake-ready." Read the dossier and the
product context. **Infer first, ask last** — a question a readable file answers is a
skill bug. Pre-fill the `References & sources to use` section with the concrete
files you found (business narratives, overlapping specs) so they aren't re-hunted at
`drafting`.

### 2. Probe overlap + bundling

Check the roadmap + registries: does this idea overlap, supersede, or depend on an
already-minted initiative? If it duplicates one, recommend `parked` or `dropped`
rather than shaping a redundant item.

> **When the orchestrator is not reachable, degrade — do not stop.** The roadmap
> and `features/INIT-*.md` reads are read-only enrichment, and this skill's own
> subject (`docs/product/backlog/`) lives in this repo. If they cannot be
> resolved, shape the idea from the backlog alone and say so in the report:
> *"Overlap against minted work was not checked — orchestrator registries
> unreachable."* An unchecked overlap is a caveat on the recommendation; a hard
> stop here would make the skill unusable in any project without a sibling
> orchestrator checkout, which is the coupling authoring #26 is removing.

Then check the **backlog itself**: do other
open ideas belong with this one as a single initiative? If so, surface the bundle
candidate — bundling is proposed here, confirmed by the human, never auto-applied.

### 3. Ask — one batched round

Present a single batched set of shaping questions, only for gaps the files left.
Aim at the four readiness criteria specifically:
- Problem — a real pain/opportunity, not a pre-baked solution?
- Value — the one-sentence user-observable outcome.
- Scope + boundary — coarse in/out; bounded enough to mint.
- Target repos — which components it spans.
Plus any **[blocking]** unknown that would stop intake, (if raised in step 2)
the bundling decision, track and theme when the dossier has neither, and (when the
project scores, §5) the proposed estimate for the human to confirm or adjust. Non-blocking unknowns are recorded as `[carry]` and ride into
`drafting`.

**Write the markers exactly as the contract reads them**
(`docs/coordinator-contract.md`): each question is one list item under
`## Open questions` carrying `**[blocking]**` or `**[carry]**`. When the human answers
a blocking question, change its marker to `**[resolved]**`, add the answer after it,
and append a dated `Decision log` line. Do not delete it: a coordinator shows the
open ones as the decision a person owes.

### 4. Write the dossier + readiness

Fill the dossier sections from the answers (trace every clause to a file or an
answer; invent nothing). Complete the `Mint plan` so intake's handoff is mechanical
(title, `involved_repos`, `autonomy_default`, scope sentence, bundled-ideas list).
Append a dated `Decision log` line for any consequential call. Check each readiness
box now satisfied. Flip dossier `state:` to `shaping` on first substantive edit and
mirror it to the index row.

**Every change of `state` also rewrites `state_changed`**, in the same edit, to the
current UTC time, quoted (`date -u +%Y-%m-%dT%H:%M:%SZ`): `idea → shaping` here,
`shaping → ready` in §7, a revert to `shaping`, and each follower of a bundle whose
state moves with its lead. A write that leaves `state` as it was leaves
`state_changed` alone, and a time is never backdated or guessed. When you show the
time to the human, show it in their local time zone.

### 5. Estimate the scores

**When `docs/product/scoring/criteria.md` is absent, skip this step** and say once in
the result that the project does not score its backlog yet (starter:
`.specfuse/authoring/templates/backlog-scoring-criteria.template.md`). Scoring is
optional; an unscored project reaches `ready` exactly as before.

When it is present, the dossier carries a `scores` block before it can be `ready`:

```yaml
scores:
  ci: 7                  # customer impact, 1-10, higher is better
  bv: 6                  # business value
  tf: 8                  # strategic fit
  coi: 4                 # cost of implementation, higher is worse
  r: 3                   # risk, higher is worse
  criteria_revision: 2   # criteria.md `revision:` this estimate was made under
  estimated: "YYYY-MM-DD"  # today, quoted
```

1. **Propose, then confirm.** For each criterion propose an integer 1–10 with one
   line of evidence: the anchor in `criteria.md` it matches, and the dossier section
   that places it there (Value & outcome for CI and BV, Sizing & risk and Affected
   repos for COI and R). COI uses the project's buckets, not a guess at agent cost.
   Put the five proposals in the batched round (§3); the human's numbers win.
2. **Never invent a number.** If a criterion has no evidence and the human gives
   none, leave the whole `scores` block out and name the gap; do not write a
   placeholder 5. A partial block is invalid (`rank` rejects it).
3. **Write the block** with `criteria_revision` set to `criteria.md`'s current
   `revision:` and `estimated` to today, **quoted** (`estimated: "2026-12-04"`).
   Unquoted, YAML reads a date object; the registry schema takes a string and
   rejects it at mint, and `rank` rejects it before that. Write no other keys:
   the block is closed to the seven shown.
4. **Re-estimates are logged.** When the dossier already has `scores` and is in
   `shaping` or later, any changed value gets a dated `Decision log` line with the old
   and new values and the reason, e.g. `2026-12-04 — re-estimated COI 4 → 7: needs
   the supplier repo too.` Update `criteria_revision` and `estimated` with it.
   Re-scoring because `criteria.md` moved to a newer revision is a re-estimate too,
   even when every number stays the same.
5. **Bundles score once, on the lead.** Followers carry no `scores`; `rank` skips
   them. When a bundle forms after followers were scored, estimate the bundle as a
   whole on the lead and remove the followers' blocks, logging both.
6. Theme and track are not inputs. Do not nudge a score because of the subject.

After writing, point at `specfuse authoring rank` to refresh
`docs/product/BACKLOG_RANKED.md`. Do not run it unless asked: the ranking belongs to
the groom, not to one idea's shaping.

### 6. Apply bundling (if decided)

On a confirmed bundle: pick the lead dossier, set its `bundles: [IDEA-…]`, set each
follower's `bundled_into: <lead>`, and record the rationale in the lead's
`Related ideas & bundling` section + `Decision log`. Followers shape toward the same
`ready` as the lead; at mint they all flip to `minted` on the lead's INIT.

### 7. Flip to ready (or stop at shaping)

If all four readiness boxes are checked, no `[blocking]` unknown remains, and —
when the project scores (§5) — the dossier (or, for a bundle, the lead) has a
complete `scores` block, set the dossier + row to `ready` (and `state_changed`, §4). A missing estimate is
named like a missing readiness box; it is not a fifth checklist item in the dossier. If a box can't be checked, leave it `shaping` and name
exactly what's missing.

**`ready` means cleared to have its specs authored — not cleared to mint.** Tell
the human both things that are now available, and that neither is done by this
skill:

1. **Author the specs.** Two paths, and both end at the same handoff manifest:
   *interactively*, with `spec-drafting` and friends in a session; or *dispatched
   to the loop*, as a feature whose deliverable is the spec tree (spec front-end
   `authored` — `.specfuse/docs/methodology.md` §10). When one is cut, record its
   id in the dossier's `graduated_to` and the day it started in `started`
   (`YYYY-MM-DD`), in the same edit. If that feature is abandoned and another
   started, repoint `graduated_to` and keep the first `started`. When
   `prepare-handoff` publishes the manifest, the idea becomes `specified`, which is
   the intake-eligible state.
   For a bundle, intake still runs once on the lead and consumes every bundled
   dossier.
2. **Offer to publish it to GitHub**, if `github.ideas.repo` is configured — so
   the idea can be assigned and planned on a board while the specs are authored.
   Ask; never publish on the transition. Publishing is outward-facing and cannot
   be undone once people have seen it, and this cluster's house rule is that a
   skill proposes and a human disposes. See `ideation-publish`.

**Why the specs are not authored here.** Spec work belongs inside the gate cycle —
human work-unit review at `arm-gate`, the validation oracle, the
whole-tree-validates and structural-assertion rules. A backlog state offers none
of that, which is why this skill still ends at `ready` and hands off.

### 8. Result

Emit the RESULT block. `status: complete` = dossier written and state advanced
(`shaping` or `ready`) honestly per the checklist, with the index row in step. Never
check a box the evidence doesn't support to force a `ready`.

## Version

**v0.3.** One batched question round; four readiness criteria; lead/follower
bundling. v0.2 adds the scoring estimate before `ready` and track/theme
(authoring#215, decision `docs/decision-backlog-themes-and-scoring.md`). v0.3
rewrites `state_changed` with every change of `state`, and answers a blocking
question by marking it `**[resolved]**` (`docs/coordinator-contract.md`). Expected to grow as real ideas are shaped — which criterion most often
blocks `ready`, how often ideas genuinely bundle, and how much overlap-probing earns
its cost.
