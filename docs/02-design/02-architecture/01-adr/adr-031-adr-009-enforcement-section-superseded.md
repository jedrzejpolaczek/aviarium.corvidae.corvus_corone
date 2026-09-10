# ADR-031: ADR-009's Enforcement Section Is Superseded by ADR-013, ADR-015 and ADR-020

<!--
STORY ROLE: Applies the ADR-025 partial-supersession convention to a case ADR-025 itself did not
cover. ADR-009's own Decision section was corrected in place by a 2026-09-09 dated note; its
Enforcement section, lower in the same document, was not, and still describes a validation
mechanism three later ADRs independently removed the ground from under.

CONNECTS TO:
  → adr-009-problem-instance-diversity-requirements.md : the ADR whose Enforcement section this corrects
  → adr-013-study-lifecycle-draft-then-locked.md        : replaces "Study plan submission" with lock_study()
  → adr-015-exception-hierarchy-authority.md            : DiversityValidationError is not in the exclusive taxonomy
  → adr-020-entity-versioning-immutable-entities.md     : Problem Instances cannot be "corrected" in place
  → adr-025-superseded-clauses-of-accepted-adrs.md      : the convention this ADR applies
  → docs/04-scientific-practice/01-methodology/01-benchmarking-protocol.md : already follows the corrected mechanism
  → CLAUDE.md                                           : gains a row for this reversal
-->

---

**Status:** Accepted

**Date:** 2026-09-10

**Deciders:** Core maintainers, technical lead

---

## Context

ADR-009 (2026-03-24) fixes the D-1/D-2/D-3 problem-diversity floor. Its own Decision section
carries a dated note (2026-09-09) that already states the corrected mechanism: D-1, D-2 and D-3
are checked at `lock_study()` and reject the Study with a `ValidationError` naming the failing
rule, unless the Study is declared exploratory (cross-entity rule `CV-021`).

ADR-009's **Enforcement** section, immediately below, was never updated to match. It still
states:

- validation at "**Study plan submission**", raising a class called `DiversityValidationError`,
  after which "the Study is not persisted";
- a second re-validation at "**Experiment start**", in case a Problem Instance's `noise_level`
  "was corrected" between submission and start.

Three later, independently accepted ADRs reverse each clause without naming ADR-009:

1. **ADR-013** (Study lifecycle: draft → locked) replaces "Study plan submission" with the
   `lock_study()` transition. A Study *is* persisted before that point, as a draft — the
   Enforcement section's claim that "the Study is not persisted" no longer describes any point
   in the lifecycle.
2. **ADR-015** (exclusive exception taxonomy, rooted at `CorvusError`) does not include
   `DiversityValidationError`. The class the Enforcement section names does not exist in the one
   taxonomy every interface implementation must raise from; violations are reported as
   `ValidationError`, per ADR-009's own corrected Decision section.
3. **ADR-020** (immutable entities) makes a Problem Instance immutable after registration — a
   revision is a new entity with a new UUID, not a field change. There is nothing to "re-check"
   at Experiment start, because a Problem Instance referenced by a locked Study cannot have had
   its `noise_level` "corrected" in place.

This is the same shape of defect ADR-025 names and fixes for ADR-010/ADR-023 — an accepted ADR
survived being contradicted by later, independently accepted decisions, and nothing recorded the
disagreement. `check_docs.py` cannot see it: every name involved (`ValidationError`,
`lock_study()`, `CV-021`) is a contracted name, and `DiversityValidationError` is prose inside an
ADR body, which the vocabulary gate does not check. It was found by the 2026-09-10 consistency
audit, which also confirmed that `01-benchmarking-protocol.md` — a descriptive document citing
ADR-009 — already follows the corrected mechanism (`lock_study()`, `ValidationError`, `CV-021`);
only ADR-009's own Enforcement section had not caught up with its own Decision section.

---

## Decision

**ADR-009's Enforcement section is superseded in full by ADR-013, ADR-015 and ADR-020, and by
ADR-009's own Decision-section note of 2026-09-09.** The corrected mechanism, already normative
via those three ADRs and via ADR-009's Decision section, is:

- D-1, D-2 and D-3 are checked once, at `cc.lock_study()`.
- A failing check raises `cc.ValidationError` (ADR-015) whose message names every failing rule
  and the current count/coverage — the message shape ADR-009's Enforcement section describes is
  kept; only the exception class and the trigger point change.
- There is no second, re-validation point "at Experiment start". A locked Study's problem set is
  a set of immutable Problem Instances (ADR-020); nothing about them can change between locking
  and execution, so there is nothing to re-check.
- The corrected error-message form:

```
ValidationError: Study '<id>' fails diversity requirements:
  - D-1: requires ≥5 problem instances; found 3
  - D-3: requires at least 1 stochastic problem; found 0
```

This ADR supplies, on behalf of ADR-013, ADR-015 and ADR-020 — each already accepted, each
silent on this point — the Related Documents rows connecting them to the ADR-009 clause each one
supersedes.

---

## Rationale

**Why a new ADR rather than editing ADR-009's Enforcement section directly.** ADR-009 is closed;
its body may not be edited to reflect a new decision, only its Status line, per the convention
ADR-025 states. The Enforcement section is decision text, not a supersession marker, so the fix
belongs in a new ADR, exactly as ADR-025 did for ADR-010's column table.

**Why this needed a new ADR instead of amending ADR-025.** ADR-025 names the convention and
applies it to two cases it investigated at the time (ADR-006/ADR-022 and ADR-010/ADR-023).
Extending its own Decision section to a case found a session later would be the same defect this
project keeps finding — a closed ADR edited to reflect a later discovery. The convention is
general; each newly found instance gets its own application, which is what this document is.

**Why one ADR for three superseding decisions rather than three.** ADR-013, ADR-015 and ADR-020
each reverse a different clause of the same section for a different reason, but the reader who
needs to know is the same reader — someone about to implement or re-read ADR-009's Enforcement
section — and splitting the fix three ways would require them to find three documents to learn
what one section of one ADR requires today.

---

## Alternatives Considered

### Leave it and rely on ADR-012's precedence rule

**Description:** the later ADR wins; a reader who checks ADR-013/015/020 against ADR-009 can
work out which parts of Enforcement no longer hold.

**Why rejected:** this is the alternative ADR-025 already rejected for the ADR-010 case, for the
same reason: precedence resolves a conflict a reader has already noticed, and the whole point of
the 2026-09-09/2026-09-10 audits finding this is that nobody had.

### Reissue ADR-009 in full

**Why rejected:** ADR-009's Decision section, Rationale and Alternatives Considered are all still
correct and still the record of a real 2026-03-24 decision (the D-1/D-2/D-3 floor itself is
untouched). Reissuing the whole ADR to fix one section destroys a true record to correct a false
one three sections away.

---

## Consequences

**Positive:**

- ADR-009 can no longer be read cover-to-cover and mislead a reader in its own Enforcement
  section — the section a reader most needs when implementing the check.
- The three superseding ADRs now carry the cross-reference their own Related Documents tables
  omitted, closing the same class of gap ADR-025 closed for ADR-010/ADR-023.

**Negative / Trade-offs:**

- A fourth document now has to be consulted to get the true current Enforcement rule for D-1/D-2/D-3,
  on top of ADR-009, ADR-013, ADR-015 and ADR-020 individually. Mitigated by this ADR's Decision
  section stating the corrected rule in full, so a reader need not chase all four.

**Risks:**

- **Risk:** a future ADR touches D-1/D-2/D-3 enforcement again and the same gap reopens (a fifth
  ADR reversing a clause with nothing recording it).
  **Mitigation:** none beyond the review obligation ADR-025 already names; this document does not
  invent new tooling.

---

## Related Documents

| Document | Relationship |
|---|---|
| `adr-009-problem-instance-diversity-requirements.md` | Its Enforcement section is superseded by this ADR; Status line updated |
| `adr-013-study-lifecycle-draft-then-locked.md` | Supersedes "Study plan submission"/"not persisted"; this ADR supplies the missing cross-reference |
| `adr-015-exception-hierarchy-authority.md` | Supersedes `DiversityValidationError`; this ADR supplies the missing cross-reference |
| `adr-020-entity-versioning-immutable-entities.md` | Supersedes the Experiment-start re-check of a "corrected" Problem Instance; this ADR supplies the missing cross-reference |
| `adr-025-superseded-clauses-of-accepted-adrs.md` | The convention this ADR applies |
| `docs/04-scientific-practice/01-methodology/01-benchmarking-protocol.md` | Already describes the corrected mechanism |
| `CLAUDE.md` | Gains a row listing this reversal |
