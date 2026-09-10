# ADR-033: `InterfaceViolationError` Is Scoped to Algorithm Registration Only

<!--
STORY ROLE: Applies the ADR-025 partial-supersession convention to one row of ADR-015's
taxonomy table. ADR-015 scoped `InterfaceViolationError` to "a registered Algorithm or Problem";
REF-TASK-0067's Instance Validator measurement found that `register_problem()` never actually
raises it, and asking why led to a real distinction ADR-015 did not consider.

CONNECTS TO:
  → adr-015-exception-hierarchy-authority.md   : the taxonomy table row this ADR narrows
  → adr-025-superseded-clauses-of-accepted-adrs.md : the convention this ADR applies
  → docs/03-technical-contracts/02-interface-contracts/07-cross-cutting-contracts.md : the Error Taxonomy tree
  → docs/03-technical-contracts/02-interface-contracts/06-repository-interface.md : register_problem()/register_algorithm() exception lists
-->

---

**Status:** Accepted

**Date:** 2026-09-10

**Deciders:** Core maintainers, technical lead

---

## Context

ADR-015's taxonomy table scoped `InterfaceViolationError` to "a registered Algorithm **or
Problem** does not satisfy its interface." REF-TASK-0067's implementability measurement of the
Instance Validator (Problem Repository) found the asymmetry this produced: `register_algorithm()`
lists `InterfaceViolationError` in `06-repository-interface.md`; `register_problem()` lists only
`ValidationError`, silently, without even flagging the omission the way the Algorithm side flags
its own open question (REF-TASK-0058, how the check obtains the implementation).

The omission is not a gap to fill symmetrically. An Algorithm Instance registration wraps
executable code — a class implementing `suggest`/`observe`/`initialize`/etc. — which either does
or does not satisfy `03-algorithm-interface.md`; that is a real interface-conformance question. A
Problem Instance registration is a data record: fields, bounds, an objective specification. It
implements nothing. "Does this Problem Instance satisfy the Problem Interface" is not a question
that can fail in the way "does this class implement these methods" can — a Problem Instance
either has the required fields in the required shape, which `ValidationError` already covers, or
it does not.

---

## Decision

**`InterfaceViolationError` is scoped to Algorithm registration only.** `register_problem()`
never raises it; every rejection of a Problem Instance is `ValidationError`. The Error Taxonomy
tree in `07-cross-cutting-contracts.md` is corrected to `(§2 Algorithm only)`.

---

## Rationale

**Why not extend the check to Problem Instance instead of narrowing the exception.** There is
nothing to check. `02-problem-interface.md` defines methods a *Problem implementation* (code)
must provide; the Problem *Instance* (the data record `register_problem()` validates) is not that
code — it is a description consumed by whatever code implements the Problem Interface at
evaluation time. Registration validates the description's shape, which is exactly
`ValidationError`'s job.

**Why this matters beyond naming.** Before this ADR, an implementor reading
`06-repository-interface.md`'s asymmetry (the Algorithm side flags its open question; the Problem
side is silent) had no way to tell "not yet specified" from "does not apply." This ADR states
which one it is.

---

## Alternatives Considered

### Add `InterfaceViolationError` to `register_problem()` for symmetry

**Why rejected:** there is no interface-conformance check to raise it for — see Rationale. Adding
the exception without a check that can produce it would be a dead code path, and the taxonomy
rule (`07-cross-cutting-contracts.md`) is that a class exists because a failure kind exists, not
by symmetry with a sibling method.

---

## Consequences

**Positive:**

- Resolves one of the Instance Validator's four measured gaps (REF-TASK-0067) without inventing a
  check that does not correspond to anything registration actually verifies.
- The asymmetry between `register_algorithm()` and `register_problem()`'s exception lists is now a
  stated decision, not a silent gap indistinguishable from an oversight.

**Negative / Trade-offs:**

- None identified — this narrows a taxonomy scope to match what the system actually does, rather
  than changing behaviour.

---

## Related Documents

| Document | Relationship |
|---|---|
| `adr-015-exception-hierarchy-authority.md` | Its taxonomy table row for `InterfaceViolationError` is narrowed by this ADR; Status line updated |
| `adr-025-superseded-clauses-of-accepted-adrs.md` | The convention this ADR applies |
| `docs/03-technical-contracts/02-interface-contracts/07-cross-cutting-contracts.md` | Error Taxonomy tree, corrected |
| `docs/03-technical-contracts/02-interface-contracts/06-repository-interface.md` | `register_problem()`'s exception list, already `ValidationError`-only and now stated as deliberate |
