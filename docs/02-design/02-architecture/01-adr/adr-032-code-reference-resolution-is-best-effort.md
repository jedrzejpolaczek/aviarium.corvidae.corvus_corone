# ADR-032: `code_reference` Resolution Is Best-Effort, Never a Hard Network Dependency

<!--
STORY ROLE: Closes half of REF-TASK-0058 — whether registering an Algorithm Instance fetches
`code_reference` over the network or only checks its form. Both answers alone were wrong: a pure
form check misses a reference that looks pinned but points nowhere; a hard live fetch breaks
registration exactly where ADR-011 already promised the system would keep working — offline HPC
systems with no internet access.

CONNECTS TO:
  → adr-011-visualization-technology.md        : the offline-HPC guarantee this ADR must not break
  → adr-017-seed-derivation-and-collision-detection.md : the precedent for a "chosen once, archived" reproducibility anchor
  → docs/03-technical-contracts/01-data-format/03-algorithm-instance.md : the `code_reference` validation rule
  → docs/03-technical-contracts/02-interface-contracts/06-repository-interface.md : register_algorithm() preconditions
  → docs/03-technical-contracts/04-public-api-contract.md : cc.register_algorithm(), CodeReferenceError
  → docs/GLOSSARY.md                            : code_reference definition
-->

---

**Status:** Accepted

**Date:** 2026-09-10

**Deciders:** Core maintainers, technical lead

---

## Context

`code_reference` is the reproducibility anchor for every Run of an Algorithm Instance — a git
commit SHA or a pinned package version string. `03-algorithm-instance.md` requires it to be
"resolvable and version-pinned" but never says how registration checks "resolvable": whether
`register_algorithm()` fetches the reference (a network call to a git remote or a package index)
or only checks its lexical form (a regex for a full SHA or an exact `pkg==x.y.z` pin, rejecting
branch names and `HEAD` on sight). REF-TASK-0058 named this as one of the Instance Validator's
unimplementable rules.

The two answers considered alone both fail. Form-only checking accepts a syntactically pinned
reference that points at a commit that was force-pushed away, a private repository the researcher
does not actually have access to, or a package version that was yanked — exactly the silent
irreproducibility Principle 19 exists to prevent. A hard live fetch, required to succeed before
registration completes, breaks registration on any machine without outbound network access — and
ADR-011 already established, for a different surface, that this system is used on "HPC systems
without internet access" and must keep working there.

---

## Decision

**`code_reference` resolution is attempted, never required.** `register_algorithm()`:

1. Always performs the **form check**: the reference must match a full git commit SHA
   (`git+https://.../repo@<40-hex-char-sha>`, or an equivalent full-SHA form for other VCS) or an
   exact pinned package version (`pkg==X.Y.Z`, no ranges, no `*`). A reference that is a branch
   name, a tag, `HEAD`, or an unpinned/ranged version fails the form check and registration is
   rejected with `CodeReferenceError` — this case never depends on network access and is never
   skipped.
2. **Attempts** a live resolution — `git ls-remote` for a git SHA, a package-index metadata query
   for a pinned package — with a short timeout (5 seconds). If it succeeds and the reference does
   not exist, registration is rejected with `CodeReferenceError`: a well-formed reference to
   nothing is still not reproducible.
3. If the live resolution cannot be attempted at all (no network route, DNS failure, timeout) —
   as opposed to succeeding and reporting the reference missing — registration **proceeds**. The
   Algorithm Instance record's `context` gains an informational note,
   `"code_reference not live-verified: <reason>"`, carried through to `get_algorithm()` so a later
   reader can see the anchor was never actually confirmed to resolve. This is not a new field on
   `AlgorithmInstance` — it travels in the existing `context` mechanism every `CorvusError` and,
   here, every successful registration already carries.

The distinction that matters is not "was the check attempted" but "did the check run and find a
problem, or did the check simply not run." Only the first blocks registration.

---

## Rationale

**Why not form-only.** The form check catches every case a researcher can get wrong by typing —
a branch name, an unpinned version — but not the case where the reference is syntactically
perfect and substantively dead. Principle 19 (full reproducibility) is not satisfied by "the
string looks like it should work."

**Why not a hard live fetch.** ADR-011 already committed this project to offline HPC use for a
different surface (interactive visualizations) for a concrete reason — "required for offline use
on HPC systems without internet access." Registration is exactly the kind of operation a
researcher might run in a batch job submitted to such a system, ahead of the actual Study
execution. Making it hard-fail on absent network access would mean the system cannot onboard a
new algorithm at all in the environment ADR-011 already promised to support.

**Why an informational note rather than silence.** A best-effort check that silently degrades to
"nothing was verified" produces exactly the false confidence ADR-011's own reasoning warns
against elsewhere in this corpus — a researcher reading a successful registration would have no
way to know whether the anchor was actually confirmed. The note costs one string in a field the
record already has.

**Why a timeout of 5 seconds and not a retry policy.** Retries turn a fast, deterministic
registration into a slow, non-deterministic one for the common case (network genuinely
unavailable) while adding nothing for the case a retry would actually help (a transient blip).
Registration is a one-time action per Algorithm Instance, not a hot path; a researcher who wants
certainty can re-run it once connectivity is confirmed, and the second registration attempt
overwrites nothing — Algorithm Instances are immutable (ADR-020), so a failed live check on one
registration does not corrupt anything to retry against.

---

## Alternatives Considered

### Form check only

**Why rejected:** accepts references that will not resolve when someone actually needs the code —
the exact failure mode `code_reference` exists to prevent.

### Hard live fetch, registration fails without network

**Why rejected:** contradicts ADR-011's already-established offline-HPC guarantee, on a surface
(registration) more likely to run in a disconnected batch context than the surface ADR-011 was
written for.

### Defer verification entirely to a separate `corvus verify`-style command

**Description:** register without any resolution attempt; let the researcher run a separate
integrity check later, analogous to `cc.verify_experiment()` (REF-TASK-0054).

**Why rejected:** `cc.verify_experiment()` checks completed Experiment data, which already exists
and can be checked exactly. A `code_reference` check is checking an external system's future
availability, which can change between verification and use — deferring it entirely removes the
one point (registration time) where catching a typo is cheapest, before any Runs have used the
Algorithm Instance.

---

## Consequences

**Positive:**

- Registration works unconditionally on disconnected HPC systems, consistent with ADR-011.
- A syntactically pinned but dead reference is still caught whenever network access exists at
  registration time — the common case for an interactive researcher workstation.
- No new schema field: the note travels in the `context` mechanism that already exists.

**Negative / Trade-offs:**

- A reference registered offline and never re-verified can sit unconfirmed indefinitely. Nothing
  in V1 prompts a researcher to re-check it later — `cc.verify_experiment()` checks Experiment
  data, not registry entries, so it does not cover this case.
- The 5-second timeout is a a guess, not a measurement; it may need revisiting once real HPC
  network conditions are observed.

**Risks:**

- **Risk:** A researcher misreads "registration succeeded" as "the code_reference was confirmed to
  resolve," missing the `context` note.
  **Mitigation:** none beyond the note itself in V1; a CLI-level warning surfaced at registration
  time is a reasonable IMPL-002 addition but is an implementation decision, not a contract one.

---

## Related Documents

| Document | Relationship |
|---|---|
| `adr-011-visualization-technology.md` | The offline-HPC guarantee this ADR extends to registration |
| `adr-017-seed-derivation-and-collision-detection.md` | Precedent for a reproducibility anchor chosen once and archived |
| `adr-020-entity-versioning-immutable-entities.md` | Why a failed live check can simply be retried by re-registering |
| `docs/03-technical-contracts/01-data-format/03-algorithm-instance.md` | `code_reference` validation rule, corrected to this mechanism |
| `docs/03-technical-contracts/02-interface-contracts/06-repository-interface.md` | `register_algorithm()` preconditions |
| `docs/03-technical-contracts/04-public-api-contract.md` | `cc.register_algorithm()`, `CodeReferenceError` |
| `docs/GLOSSARY.md` | `code_reference` definition |
