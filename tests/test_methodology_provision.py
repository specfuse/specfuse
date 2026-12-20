#
# Copyright 2026 Specfuse contributors
# Licensed under the Apache License, Version 2.0. See LICENSE.
#
"""The umbrella ships the core substrate and lays it into a repo.

Follow-up #3 of `decision-authoring-execution-boundary.md` requires the shared
substrate contract to ship from core, so neither plane imports the other. Before
this it shipped from nowhere at all — a built wheel carried ten entries and not one
line of `methodology/` — which is why consumers hand-copied it out of git, why
core's event schema drifted two releases behind the orchestrator's (#135), and why
the working authoring deployment resolved contracts through a sibling checkout.

Two things are asserted here, and the first is the one that would rot silently:

1. **The package actually carries the substrate.** `packaged_root()` is a
   directory of real files that matches `methodology/`. A provisioning function
   that faithfully copies an empty directory would pass every behavioural test
   ever written about it.
2. **Provisioning writes into its own slot.** `.specfuse/methodology/`, never
   `.specfuse/rules/` or `.specfuse/schemas/`, which `loop-init` owns. The
   ownership manifest's invariant is one writer per `(target, install path)`, and
   two upgraders on one slot is the failure it exists to prevent.
"""

from __future__ import annotations

import io
import posixpath
import re
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from specfuse import cli, methodology

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "methodology"


class TestPackagedSubstrate(unittest.TestCase):

    def test_the_installed_package_carries_the_substrate(self):
        # If this fails, the build backend did not mirror. Everything else in this
        # file would still pass against an empty directory.
        self.assertTrue(
            methodology.is_available(),
            f"no substrate at {methodology.packaged_root()} — build backend did not "
            "mirror methodology/ (see _build/backend.py)")

    def test_the_mirror_matches_the_canonical_source(self):
        packaged = set(methodology.substrate_files())
        canonical = {p.relative_to(SOURCE) for p in SOURCE.rglob("*") if p.is_file()}
        self.assertEqual(canonical, packaged,
                         "the packaged mirror and methodology/ disagree on contents")

    def test_the_mirror_is_byte_identical(self):
        root = methodology.packaged_root()
        for rel in methodology.substrate_files():
            with self.subTest(rel=str(rel)):
                self.assertEqual((SOURCE / rel).read_bytes(), (root / rel).read_bytes())

    def test_the_substrate_carries_the_rules_and_schemas_consumers_cite(self):
        names = {p.as_posix() for p in methodology.substrate_files()}
        for expected in ("schemas/event.schema.json",
                         "rules/correlation-ids.md",
                         "rules/never-touch.md",
                         "glossary.md"):
            self.assertIn(expected, names)


class TestProvisionedSubset(unittest.TestCase):
    """The contract and core's own prose are laid into a repo; `concepts/` is not.

    The wheel carries the whole substrate — provisioning more later is a change
    to `PROVISIONED_SUBTREES`, not to packaging. What ships is `rules/`,
    `schemas/`, `glossary.md` and `overview.md`, with every file either
    byte-identical to the loop scaffold's copy, absent from it, or a recorded
    stale-loop case below.

    There is no `methodology.md` in core at all: the loop owns the gate-cycle
    contract and ships it as `.specfuse/docs/methodology.md` (#137).
    """

    def test_the_contract_and_the_core_prose_are_provisioned(self):
        tops = {rel.parts[0] for rel in methodology.provisioned_files()}
        self.assertEqual({"rules", "schemas", "glossary.md", "overview.md"}, tops)

    def test_concepts_are_repository_reading_not_provisioned(self):
        tops = {rel.parts[0] for rel in methodology.provisioned_files()}
        self.assertNotIn("concepts", tops)

    def test_core_does_not_carry_a_methodology_md(self):
        # The loop owns it (#137). A copy here is how the last one went stale:
        # nothing kept it in step, and it drifted into saying false things while
        # still reading as canonical.
        self.assertFalse((SOURCE / "methodology.md").exists())
        names = {rel.as_posix() for rel in methodology.substrate_files()}
        self.assertNotIn("methodology.md", names)

    def test_provisioned_links_resolve(self):
        """A relative link in a provisioned file must land on another provisioned
        file. In a consumer repo nothing else is there — which is why everything
        `overview.md` points at outside the provisioned set, and the glossary's
        one link into this repository's docs/, are absolute URLs."""
        provisioned = {rel.as_posix() for rel in methodology.provisioned_files()}
        link = re.compile(r"\]\(([^)\s]+)\)")
        broken = []
        for rel in methodology.provisioned_files():
            if rel.suffix != ".md":
                continue
            text = (SOURCE / rel).read_text(encoding="utf-8")
            for target in link.findall(text):
                if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                    continue  # absolute URL, or an anchor within the file
                path = target.split("#", 1)[0]
                resolved = posixpath.normpath(posixpath.join(rel.parent.as_posix(), path))
                if not (resolved in provisioned
                        or any(p.startswith(resolved.rstrip("/") + "/")
                               for p in provisioned)):
                    broken.append(f"{rel.as_posix()} -> {target}")
        self.assertEqual([], broken,
                         "provisioned files link to paths that are not provisioned:\n  "
                         + "\n  ".join(broken))

    def test_the_wheel_carries_the_unprovisioned_substrate_too(self):
        # Not provisioned is not the same as not packaged — otherwise provisioning
        # it later means changing the build rather than one tuple.
        names = {rel.as_posix() for rel in methodology.substrate_files()}
        for present in ("glossary.md", "overview.md",
                        "concepts/architecture-addendum-gates-and-iterative-planning.md"):
            self.assertIn(present, names)

    # Provisioned files that currently differ from the loop scaffold's copy.
    #
    # EMPTY is the intended steady state (one entry today, below): every provisioned file is
    # byte-identical to the loop's copy or absent from it, which is the premise
    # `methodology.py` provisions on at all. It held three schemas from
    # specfuse/loop#1433 — core adopted the widened correlation-ID patterns in
    # #135 and the loop had not re-vendored, so a scaffolded repo carried two
    # copies of one contract disagreeing on which work-unit IDs are legal. Loop
    # 0.12.1 re-vendored; the floor in pyproject.toml is what keeps it true.
    #
    # Re-adding an entry is allowed but held to a higher bar than "documented":
    # it must be a case where core is RIGHT and the loop is stale, with the fix
    # already filed — not an open editorial question. The prose is the opposite
    # (both sides legitimate) and is withheld from provisioning entirely rather
    # than waived here.
    #
    # WHICH SIDE IS CANONICAL: this one. Core owns `methodology/`; the loop
    # VENDORS it (specfuse/loop#130, "vendor shared substrate from methodology
    # core; drop cross-repo path dep") and each vendored file says so in its own
    # text — "This rule is core substrate." A divergence therefore means one of
    # two things, and they are not symmetric:
    #
    #   * the loop has not re-vendored a core change yet — the #135 case above,
    #     the one this waiver set exists for;
    #   * the loop EDITED its vendored copy — not a stale copy but a downstream
    #     write to an upstream contract. Never waive that one. The edit is
    #     back-ported here (or dropped, if it was loop-specific and never
    #     belonged in a shared rule), and core stays the place it is authored.
    #
    # Naming the direction because the second case shipped undetected: loop
    # 3194d24 vendored a `verification-discipline.md` edit from a core working
    # tree that was never committed, so specfuse-loop 0.17.0 carried wording
    # this repository had never seen and this test was what caught it — on the
    # publish PR, after the loop release was tagged and on PyPI. The loop side
    # is guarded since specfuse/loop#3286: `sync-scaffold.sh` refuses to vendor
    # from a core checkout with uncommitted changes to a vendored file. This
    # test remains the backstop for everything that guard cannot see.
    #
    # Empty is the intended resting state, and the state today.
    #
    # The last entry was rules/correlation-ids.md: core reworded line 13 when
    # the loop became the owner of methodology.md (#137), and the loop's
    # vendored copy still carried the old line. That entry named its own
    # expiry — "clears when the loop re-vendors (specfuse/loop#3336) and a loop
    # release carries it — `test_no_scaffold_waiver_outlives_its_cause` fails
    # that day, which is the signal to delete this entry". specfuse-loop
    # 0.22.1 carries the re-vendored rule, the guard failed exactly as
    # written, and the entry is deleted. Every publish PR was blocked on it.
    # Keyed feature IDs (specfuse/specfuse#232): core widened the grammar and
    # event schemas ahead of the loop, and five entries waived the gap.
    # specfuse-loop 0.31.0 carries the re-vendored copies, the guard failed
    # exactly as written, and the entries are deleted.
    # rules/never-touch.md (specfuse/specfuse#225): core added a paragraph
    # pointing the generated-tree rule at `specfuse gen-contract`, ahead of the
    # loop. specfuse-loop 0.36.0 carries the re-vendored rule
    # (specfuse/loop#3702), the guard failed exactly as written on the nightly
    # component-compat run (#266), and the entry is deleted.
    # schemas/event.schema.json (specfuse/orchestrator#154, #155): core added the
    # event types feature_dispatched and feature_label_changed ahead of the loop.
    # Clears when a specfuse-loop release carries the re-vendored schema —
    # `test_no_scaffold_waiver_outlives_its_cause` fails that day; delete the entry.
    KNOWN_SCAFFOLD_DIVERGENCES: set[str] = {"schemas/event.schema.json"}

    def _scaffold_seed(self) -> Path:
        try:
            from specfuse.loop import scaffold as loop_scaffold
        except ImportError:  # pragma: no cover - components are hard deps
            self.fail("specfuse-loop is a hard dependency and must be importable")
        return Path(loop_scaffold.__file__).resolve().parent / "data"

    def _diverged_from_scaffold(self) -> set[str]:
        seed, root = self._scaffold_seed(), methodology.packaged_root()
        return {rel.as_posix() for rel in methodology.provisioned_files()
                if (seed / rel).is_file()
                and (seed / rel).read_bytes() != (root / rel).read_bytes()}

    def test_nothing_unexpected_contradicts_the_loop_scaffold(self):
        # Why this subset is safe to provision: every file is absent from the
        # loop's scaffold, byte-identical to it, or a known stale-loop case.
        # Anything else would put two different truths in one repo unannounced.
        unexpected = self._diverged_from_scaffold() - self.KNOWN_SCAFFOLD_DIVERGENCES
        self.assertEqual(
            set(), unexpected,
            "these differ from the loop scaffold with no recorded reason:\n  "
            + "\n  ".join(sorted(unexpected)))

    def test_no_scaffold_waiver_outlives_its_cause(self):
        # Vacuous while the waiver set is empty, and kept for the next time it is
        # not. Same discipline as test_substrate_drift: an exception that survives
        # its condition is how the next divergence passes unnoticed.
        stale = self.KNOWN_SCAFFOLD_DIVERGENCES - self._diverged_from_scaffold()
        self.assertEqual(
            set(), stale,
            "the loop scaffold now agrees on these — delete them from "
            "KNOWN_SCAFFOLD_DIVERGENCES:\n  " + "\n  ".join(sorted(stale)))


class TestProvision(unittest.TestCase):

    def test_writes_every_file_under_its_own_slot(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            written = methodology.provision(target)
            self.assertEqual(len(written), len(methodology.provisioned_files()))
            for rel in written:
                self.assertTrue(rel.startswith(".specfuse/methodology/"), rel)
                self.assertTrue((target / rel).is_file(), rel)

    def test_does_not_write_into_the_loop_scaffold_slots(self):
        # The one-upgrader invariant: `loop-init` owns .specfuse/rules/ and
        # .specfuse/schemas/. This upgrader must not touch them.
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            methodology.provision(target)
            self.assertFalse((target / ".specfuse" / "rules").exists())
            self.assertFalse((target / ".specfuse" / "schemas").exists())

    def test_dry_run_reports_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            written = methodology.provision(target, dry_run=True)
            self.assertEqual(len(written), len(methodology.provisioned_files()))
            self.assertFalse((target / ".specfuse").exists())

    def test_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            first = methodology.provision(target)
            second = methodology.provision(target)
            self.assertEqual(first, second)

    def test_overwrites_a_locally_edited_copy(self):
        # These files are core's. A local edit is drift, and preserving it would
        # recreate the divergence this mechanism exists to end.
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            methodology.provision(target)
            victim = target / ".specfuse" / "methodology" / "rules" / "never-touch.md"
            victim.write_text("tampered\n", encoding="utf-8")
            methodology.provision(target)
            self.assertNotEqual("tampered\n", victim.read_text(encoding="utf-8"))

    def test_a_package_without_the_substrate_raises_rather_than_writing_nothing(self):
        original = methodology.packaged_root
        methodology.packaged_root = lambda: Path("/nonexistent/_methodology")
        try:
            with self.assertRaises(methodology.MethodologyMissingError):
                methodology.substrate_files()
        finally:
            methodology.packaged_root = original


class TestCliIntegration(unittest.TestCase):

    def test_a_missing_substrate_is_reported_without_failing_the_command(self):
        # Additive to the scaffold: a repo that got .specfuse/ but not the
        # methodology is worse off if the command also exits non-zero and leaves
        # the caller believing nothing was written.
        original = methodology.provision

        def _boom(_target, **_kw):
            raise methodology.MethodologyMissingError("no substrate")

        methodology.provision = _boom
        err = io.StringIO()
        try:
            with tempfile.TemporaryDirectory() as tmp, redirect_stderr(err):
                written = cli._provision_methodology(Path(tmp), dry_run=False)
        finally:
            methodology.provision = original
        self.assertEqual([], written)
        self.assertIn("no substrate", err.getvalue())
        self.assertIn("reinstall", err.getvalue())

    def test_init_provisions_the_substrate(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = io.StringIO()
            with redirect_stdout(out):
                rc = cli.cmd_init(_init_args(tmp))
            self.assertEqual(0, rc)
            laid = Path(tmp) / ".specfuse" / "methodology" / "rules" / "correlation-ids.md"
            self.assertTrue(laid.is_file(), "init did not provision the substrate")
            self.assertIn("methodology file(s)", out.getvalue())


def _init_args(target: str):
    from types import SimpleNamespace
    return SimpleNamespace(target=target, dry_run=False, ci_check=None,
                           plugins=None, no_self_upgrade=True, fix=False,
                           no_network=True)


if __name__ == "__main__":
    unittest.main()
