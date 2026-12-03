<!--
Copyright 2026 Specfuse Contributors
Licensed under the Apache License, Version 2.0. See LICENSE.
-->

# The generated-code contract

A component repository receives code that a generator wrote from the spec
repository. [`never-touch.md`](../rules/never-touch.md) forbids editing that
code by hand, but a rule an agent reads is not a check anything runs. The
generated-code contract is the check: a component repository writes down what
its generated code must look like and what nobody may do to it, and a gate
fails when the tree disagrees.

## Two halves

| Half | File | Read by |
|---|---|---|
| Mechanical | `gen-contract.yml` at the repository root | `specfuse gen-contract`, on every run of the gate |
| Prose | `docs/generated-code-expectations.md` | people, agents, and the generator's QA session |

The mechanical half holds rules a machine can decide: a generated file starts
with its header, no hand-written file lives inside the generated tree, a known
backlog of violations only shrinks. Each rule names a section of the prose half
in its `doc:` field. The prose half holds everything a regex cannot judge, and
explains why each mechanical rule exists.

`specfuse gen-contract --list` prints the rules; `--explain <RULE_ID>` prints
one rule with its reason and any waiver. The contract file's full format is in
the engine's module documentation (`specfuse.loop.gen_contract`).

## Who owns what

Decided in [specfuse/authoring#171](https://github.com/specfuse/authoring/issues/171):

| Piece | Owner |
|---|---|
| The rules, any project-specific checks, the expectations doc | each component repository |
| The engine (`specfuse gen-contract`) | `specfuse-loop` |
| The `specfuse gen-contract` command and this page | Specfuse core |
| A starter contract and expectations skeleton, seeded once when a component is added | the authoring kit |
| Which `verification.yml` gates and expectations-doc sections the generator's QA session reads | the generator |

The engine lives in the loop because component repositories already run their
gates through the loop, which upgrades with the suite. The kit reaches a
component only once, when it seeds it, so it cannot keep an engine current.

## Wiring it as a gate

Add a gate under `code:` in the component's `.specfuse/verification.yml`:

```yaml
code:
  - name: gen-contract
    command: "specfuse gen-contract --quiet"
```

Exit codes, which the gate relies on:

| Code | Meaning |
|---|---|
| `0` | no `error` findings (warnings may still print) |
| `1` | at least one `error` finding |
| `2` | the check could not run: a broken contract, an unknown builtin, not a git repository |

A broken contract is `2`, never a green run. Call `specfuse gen-contract`
rather than importing the engine from a `python3` on `PATH`. On a pipx or uv
install the engine lives in the tool's own environment, and a script that
imports it from the system interpreter fails on every attempt.

## Writing rules

Every existing contract follows the same four rules, and a new one should too.

- **Every rule cites a written source.** `doc:` points at the section of the
  expectations doc, or at the spec or generator documentation, that says the
  code must be this way. A rule nobody can trace to a source is a preference.
- **Green on `main` the day it lands.** A rule that fails on arrival blocks
  every unrelated change until someone fixes the backlog under pressure. Fix the
  sites first, or freeze them (next point).
- **A backlog is frozen with a waiver, never silenced.** `waived_until: {max,
  until, reason}` lets the existing sites stand and fails on the next one.
  Deleting the rule, or narrowing its scope until it matches nothing, hides the
  next regression with the old ones. A rule whose scope matches no file fails
  for the same reason.
- **`why:` says what breaks in production.** "Style" is not a reason. Say what
  goes wrong if the rule is broken: the edit lost on the next regeneration, the
  analyzer that skips the file, the endpoint that ships without its filter.

The engine enforces the mechanics of the last three: an empty scope fails, a
waiver whose backlog has reached zero fails until it is deleted, and `why:` is
required.
