# Product Roadmap — Corvus Corone: HPO Algorithm Benchmarking Platform

<!--
Derived from: MANIFESTO.md, 01-srs/01-SRS.md, C1/C2 architecture, ADR-001,
docs/03-technical-contracts/02-interface-contracts/01-index.md, docs/03-technical-contracts/01-data-format/01-index.md, docs/03-technical-contracts/03-metric-taxonomy/01-index.md,
02-statistical-methodology.md, 01-benchmarking-protocol.md
scripts/create_github_issues.py reads this file and creates the issues that are missing on GitHub.
Generated: 2026-03-04. Updated: 2026-12-28. Update whenever a milestone closes or a new REF-TASK is created.
-->

---

> **Scope authority.** This document sequences the work. It does not define the V1 release
> scope. That is defined in
> `docs/02-design/01-software-requirement-specification/01-srs/01-SRS.md` §1 V1 Release Scope.
> Corvus Pilot (IMPL Phases 3a and 3b) and the Learner actor (IMPL Phase 4) are outside V1.

## Current State

| Area | Tasks | Status |
|---|---|---|
| MANIFESTO | — | ✅ Principles and anti-patterns AP-1..AP-7 complete |
| C1 System Context | — | ✅ All actors, external systems and explicit scope exclusions (AP-1..AP-7) defined; corrected 2026-09-10 — this row said "Principles complete" since the original documentation-rework commit and was never updated as the document grew past that |
| C2 Containers | — | ✅ Container diagram and all 11 container documents written; corrected 2026-09-10, same stale-label finding as C1 |
| C3 Components | — | ✅ 11 group indexes, decomposition and responsibility only; each component row names the contract that specifies it (ADR-028) |
| C4 Code | — | — removed by ADR-028; behaviour is specified in `03-technical-contracts/` and nowhere else |
| Architecture Decision Records | — | ✅ ADR-001..ADR-033 accepted |
| SRS | — | ✅ UC-01..UC-11, FR-01..FR-42, 6 NFRs, 16 constraints, §7 interface requirements, §8 acceptance strategy for every V1 requirement, §9 traceability |
| Statistical methodology | — | ✅ all seven sections written: three-level framework, Level 1 with VIZ-L1-01..04, Level 2 test selection and correction, Level 3 effect sizes, anytime analysis, uncertainty reporting, pitfalls |
| Metric taxonomy | REF-TASK-0014 | ✅ 9 metrics, Standard Reporting Set, selection guide; implementation references land with IMPL-011 |
| Interface contracts | — | ✅ 6 interfaces + cross-cutting; every method carries semantics, preconditions, postconditions and exceptions |
| Data format | — | ✅ 8 entity schemas (Performance Record gained `schema_version`, REF-TASK-0057), file formats, interoperability mappings, CV-001..CV-024, schema version 0.0.4 |
| Ecosystem integration | — | ✅ COCO, IOHprofiler and Nevergrad mappings documented; prototypes of the IOH and Nevergrad bridges exist, production bridges not started |
| Generalization beyond HPO | REF-TASK-0069..0080 | ⛔ Not started: problem types, data and evaluation, plan and execution record contracts. Most of IMPL-001..017 and IMPL-049..061 waits for them |
| Implementation — Core Library | IMPL-000..027, 049..061 | ⛔ Production implementation not started: IMPL-001..027 and IMPL-049..061 open. IMPL-000 (repository setup) done. Prototypes, used to check the specification, exist for IMPL-010, 023 and 025 |
| Implementation — Researcher Agent (Pilot V2) | IMPL-028..036 | ⛔ Not started *(post-V1)* |
| Implementation — Autonomous (Pilot V3) | IMPL-037..043, 047 | ⛔ Not started *(post-V1)* |
| Learner Actor | REF-TASK-0025..0030, IMPL-044..046, 048 | ⛔ Not started *(post-V1)* |

> **C3 implementability, measured three times.** The test is the audit's verdict criterion: a
> component is specified from the documentation alone, and every point where a decision has to
> be invented rather than read is counted.
>
> | Component | Before the vocabulary sweep | After it | After the semantics pass |
> |---|---|---|---|
> | Study Builder | 10 | 3 | 0 |
> | Evaluation Loop | 11 | 6 | 0 |
> | Statistical Tester | 7 | 5 | 0 |
>
> The middle column corrects an earlier entry here that recorded zero. It was measured against
> the vocabulary gate, which had reached zero, and the two were not the same thing: the gate
> finds an identifier no contract defines, and every count above is a statement that reads
> correctly and says the wrong thing. `alpha: float = 0.05` names nothing uncontracted and is a
> significance threshold chosen after the data exists, which FR-28 forbids. Two of the six
> found in the Evaluation Loop had been introduced by the sweep itself, which split
> `best_so_far` across two documents without saying which owns it.
>
> The eight remaining component groups were read against their contracts on 2026-09-09 and
> repaired; the defects are listed in that commit. What the third column does **not** claim is
> that those eight now measure zero: three components were specified end to end, not eleven.
>
> One gap was not repairable by editing and was opened as REF-TASK-0040: the Public API +
> CLI container was in V1 scope with no functional requirement behind it. Closed the same
> day as FR §4.10.
>
> **Fourth measurement, 2026-09-09 (consistency audit).** Re-measured with the same method but a
> wider reading rule: a citation counts as read only if the *cited section says the same thing*.
>
> | Component | 3rd pass (against its own citations) | 4th pass (against what the citations say) |
> |---|---|---|
> | Statistical Tester | 0 | 12 |
> | Execution Coordinator | not measured | 13 |
> | LOCF Interpolator | not measured | 11 |
>
> The third column does not overturn the second; it measures a wider thing. Eight of the twelve
> for the Statistical Tester are not in the Statistical Tester page at all but in
> `02-statistical-methodology.md`, which it cites — four of them in §4, a section that has no
> content. The other two components were never in the three-component sample; the eight groups
> repaired that day were reconciled with their contracts, which is not the same as being
> measured. The verdict from three components is: not implementable from documentation alone.
>
> The pattern is the same one the second column already recorded, one level further out. The
> gate checks names; the third pass checked sentences in the component document; the fourth
> checks sentences in the documents that component points at. Each level found defects the
> previous one could not see, so the next re-measurement should assume there is another.
>
> **Fifth measurement, after the repairs of 2026-09-09.** The criterion moved with ADR-028: there
> is no per-component document to specify from, so a component is now specified from the contract
> its group index names.
>
> | Component | 4th pass | 5th pass |
> |---|---|---|
> | Statistical Tester | 12 | 3, then 0 |
> | Interpolation Strategy (was LOCF Interpolator) | 11 | 1, then 0 |
> | Execution Coordinator | 13 | not re-measured |
>
> The four that survived the repairs were found by taking the measurement rather than assuming
> it. §3.4 still required rank-biserial correlation after §4.1 had settled on Cliff's delta — a
> replacement applied to §3.5.1 and not to its neighbour, which is the failure mode the audit
> brief names, committed while writing the section that forbids it. `StatisticalTestResult` had
> nowhere to put the adjusted p-value FR-16 requires in the Report. `conclusion_scope` was
> mandatory with no shape. And the bootstrap interval of §6.2 was unseeded, which would have made
> it the one irreproducible number in a system whose point is reproducibility. All four are
> closed, which is what "then 0" records.
>
> The Execution Coordinator was not re-measured: its page is gone and the exercise was not redone
> against `04-runner-interface.md` and ADR-027, so its 13 stands unrefuted rather than improved.
> The verdict remains a statement about the components actually measured.
>
> **Sixth measurement, 2026-09-10 (second consistency audit).** Same method as the fifth, on three
> components no earlier pass had touched, plus a correction to the fifth.
>
> | Component | Before the repairs | After the repairs (self-assessed, not binding) |
> |---|---|---|
> | Limitations Enforcer | 6 | 4 |
> | Loss Auditor | 6 | 6 |
> | Instance Validator (Algorithm Registry) | 7 | 4 |
> | Statistical Tester | at least 4 (the fifth pass recorded 0) | 2 |
>
> **The fifth pass's "0" for the Statistical Tester was wrong.** The Analysis Engine index names two
> sources for that component — `05-analyzer-interface.md` and `02-statistical-methodology.md` §3 —
> and the pass read the first. §3.9 of the second defined `StatisticalTestResult` again with a
> different field set, called the adjusted p-value `corrected_p_value` against the contract's
> `p_value_adjusted` and FR-16's `adjusted_p_value`, gave `rank_biserial` as the example effect size
> a few dozen lines before §4.1 rejects it, and offered `mccnemar` as a test name no decision tree
> or enumeration contains. The fourth pass had found the earlier measurement one level too shallow;
> this one was one source too narrow.
>
> Every count left after the repairs is an open task rather than an unfinished edit: the Loss
> Auditor's six are REF-TASK-0053, the Limitations Enforcer's four are REF-TASK-0056 and
> REF-TASK-0059, the Instance Validator's four are REF-TASK-0058, and the Statistical Tester's two
> are REF-TASK-0055. Where a gap was a missing decision it was written down as one; none was closed
> by writing text that would bring a count to zero. `check_docs.py` reported zero before and after.
> It was calibrated against known-bad input first, so both zeros are real — and none of the
> findings was of a kind it can see.
>
> **The right-hand column is a self-assessment.** It was taken by the session that made the repairs,
> and a later self-check by the same session found repairs that had not propagated: `aborted` still
> in `05-analyzer-interface.md`, the pre-ADR-027 outcome rule twice in `04-public-api-contract.md`,
> registration through `corvus verify` in both registry container documents, "13 required fields" in
> the acceptance strategy, and a contract sentence on `InterfaceViolationError` that presumed a
> decision REF-TASK-0058 leaves open. All are corrected and none moves the four counts, but they are
> exactly what a repairer's own re-measurement is placed to overlook. The binding figure is taken by a
> separate session.
>
> The Execution Coordinator is still not re-measured. Its contract lost `"aborted"` in this pass,
> which bears on its 13 without re-counting them; `run_study()` still both returns an Experiment
> and raises when that Experiment fails, which is a guess that remains.

> **Seventh measurement, 2026-09-10 (second session, independent).** The binding measurement the
> sixth pass called for — taken by a session that did not make the sixth pass's repairs — on
> **three components no earlier pass had touched**, one from each of three V1 containers the
> sample had not sampled from before.
>
> | Component | Container | Kreski |
> |---|---|---|
> | Performance Record Reader | Results Store | 6 |
> | Response Mapper | Public API + CLI | 5 |
> | Instance Validator (Problem Repository) | Problem Repository | 4 |
>
> Every count is an open task, not an unfinished edit: REF-TASK-0065 (Performance Record Reader),
> REF-TASK-0066 (Response Mapper), REF-TASK-0067 (Instance Validator, Problem Repository). Editable
> findings from the same session were fixed directly: `docs/README.md`'s "two C2 documents" wording
> (three exceptions exist, per ADR-026, one of which is not C2); `cc.create_study()`'s
> self-contradiction on whether it returns a locked or draft Study (ADR-013 already settled this);
> FR-09 and the acceptance test strategy naming `seed_strategy` where ADR-017 established
> `root_seed` as the actual determinism mechanism (REF-TASK-0064 records what, if anything,
> `seed_strategy` still means); and ADR-009's Enforcement section, superseded by ADR-013, ADR-015
> and ADR-020 and never updated to match its own already-corrected Decision section — closed as
> ADR-031, which is what REF-TASK-0060 asked for.
>
> `check_docs.py` was recalibrated against known-bad input before use (a dead link and a
> non-contracted exception class were both caught; a non-contracted **field name** injected into a
> C3 descriptive document was not — the gate has no notion of field-name vocabulary, only exception
> classes). It reported 0/0/0/0/0/0 on 164 files both before and after this session's edits.
>
> Still not re-measured: the Limitations Enforcer, the Loss Auditor, the Instance Validator
> (Algorithm Registry), the Statistical Tester, and the Execution Coordinator (REF-TASK-0063
> remains open for these).

> **Eighth measurement, 2026-09-10 (third session).** Closes REF-TASK-0063: re-measured the four
> components the sixth pass's repairer self-assessed, plus the Execution Coordinator, whose page
> was removed by ADR-028 and whose 13-from-the-fourth-pass had never been re-measured against a
> current contract.
>
> | Component | Previous count | This measurement |
> |---|---|---|
> | Limitations Enforcer | 4 (self-assessed) | 2 |
> | Loss Auditor | 6 (self-assessed) | 6 |
> | Instance Validator (Algorithm Registry) | 4 (self-assessed) | 4 |
> | Statistical Tester | 2 (self-assessed) | 3 |
> | Execution Coordinator | 13 (fourth pass, stale) | 3 (fresh) |
>
> The Limitations Enforcer's drop to 2 reflects two of its four self-assessed gaps having closed
> since (unrelated fixes); its remaining two are exactly REF-TASK-0056 and REF-TASK-0059, both
> still open. The Loss Auditor is unchanged — REF-TASK-0053 (the missing Ecosystem Bridge
> contract) accounts for all six and is still fully open. The Instance Validator is unchanged at
> four — REF-TASK-0058 accounts for all of them; the `01-contribution-guide.md` §2→§3 citation
> fix made the same session is orthogonal to this count. The Statistical Tester's apparent rise
> from 2 to 3 is not a regression: REF-TASK-0055's naming half closed in this session
> (`p_value_adjusted` now used uniformly), and the previously-bundled "field-set mismatch" note
> decomposed, on actual measurement, into three independently-guessable decisions (which fields
> to add, how to shape `effect_size`, how to compose `conclusion_scope`) — the count is more
> granular, not larger in substance.
>
> **The Execution Coordinator's 3 is the first real re-measurement since the fourth pass.** ADR-027
> is confirmed to have removed seven of the old thirteen items outright (`on_failure`, reopened
> `max_workers`, `timeout_s`, `memory_limit_mb`, the `skipped`/`aborted` Run statuses, the
> `partial` Experiment status, `skipped_count`); ADR-017's seed mechanism resolved the seed-related
> items. Three new gaps were found fresh, none overlapping the removed seven: whether the
> Execution Coordinator wraps `run_study()` wholesale or independently loops `run_single()` (the
> two candidate sources disagree on granularity); which component actually calls
> `experiments.create_experiment()`/`update_experiment()`; and `resume()` being defined in
> `04-runner-interface.md` but exposed by no facade function and assigned to no named
> sub-component. None of the three is closed by this measurement; they are new REF-TASK material
> the audit brief's own rule against inventing decisions keeps this session from resolving alone.
>
> This session also read every SRS layer the prior two audits left unread — UC-03, UC-06 through
> UC-11, IR §7.4/§7.5, the constraints, and the two remaining NFRs — and fixed three findings from
> that reading directly: UC-10 and UC-11 both claimed no FR existed for them when FR-37/FR-38
> already did and already cited them by name; CONST-TECH-06 cited only the ADR-006 clauses ADR-022
> already superseded, though its own content already matched ADR-022; and `06-interface-requirements/05-ir-7.4-hpc-cloud.md`
> cited a "Milestone 1 or 2" absent from `ROADMAP.md`'s actual milestone scheme. One finding was
> left open rather than guessed at: three Learner-actor use cases each coin a participant name
> (`Algorithm Help Module`, `Genealogy Module`, `Interpretation Support`) that exists nowhere else
> in the corpus — filed as REF-TASK-0068.

---

## GitHub Milestones

Eight milestones group all open documentation and design tasks. The consistency-audit findings
of 2026-09-09 and 2026-09-10 (REF-TASK-0041..0063) are filed under the topical milestone each
belongs to, alongside the tasks that established the document they correct — not under a
separate audit milestone; only what the third, independent 2026-09-10 session could not close
by editing keeps its own milestone below.

| Milestone | Focus |
|---|---|
| V1 Core — Contracts & Architecture | SRS §4/§5/§7/§8, interface contracts, data format, GLOSSARY, MANIFESTO anti-patterns, CLI spec, report format, competitive differentiation, LocalFileRepository structure, public API + CLI facade gaps, exception taxonomy, governance docs, implementability measurement — unblocked after Phases 1–2 |
| V1 Methodology — Statistics & Metrics | ECDF computation, test selection, diversity requirements, metric decisions, statistical result naming |
| V1 Interoperability — Ecosystem Integration | COCO, Nevergrad, IOHprofiler format mappings and tutorials, Ecosystem Bridge interface contract |
| V1 Infrastructure — ADRs & Technical Constraints | Python version, OS support, bulk storage format decision, ADR-010/ADR-023 and ADR-009 supersession recording, Pilot V3 governance, the C3/C4 layer's future |
| Post-V1 — Continuous Improvement | Tasks requiring empirical data from real studies before they can be completed |
| Learner Actor — Education Platform *(post-V1)* | New actor: C1/SRS/C2 updates, GLOSSARY, tutorials |
| V1 Consistency — third audit | Four decisions the 2026-09-10 second-session binding measurement could not make by editing: what `seed_strategy` still means after ADR-017, and the three-component gap count (Performance Record Reader, Response Mapper, Instance Validator for Problem Repository) |
| V1 Generalization — Specification | Algorithms in general, with HPO and classification as the two V1 problem types; a study plan that a program can check; what counts as a deviation from it (REF-TASK-0069..0080) |

---

## Milestone: V1 Core — Contracts & Architecture
> Foundation tasks: SRS functional requirements, interface contracts, data format, GLOSSARY. Unblocked after Phases 1–2 implementation.

### GLOSSARY
- [x] **[REF-TASK-0001] Extend GLOSSARY from interface-contracts and data-format** — all new terms from those documents added with precise definitions
- [x] **[REF-TASK-0002] Verify Schema Version definition against docs/03-technical-contracts/01-data-format/01-index.md** — GLOSSARY entry must use identical terminology to versioning scheme in `docs/03-technical-contracts/01-data-format/13-schema-versioning.md`

### SRS
- [x] **[REF-TASK-0009] Expand UC-01 and UC-02 into full use case descriptions** — main flow, preconditions, postconditions, failure scenarios, end-to-end tests
- [x] **[REF-TASK-0008] §4/§5/§7/§8 complete** — FR-XX from working public methods (§4), measurable NFR criteria (§5), interface requirements (§7), acceptance test strategy (§8)
- [x] **[REF-TASK-0010] §5 NFR measurable criteria** — testable pass/fail criteria for REPRO, STAT, INTEROP, OPEN, MODULAR, USABILITY
- [x] **[REF-TASK-0011] §6 Technical constraints** — Python version, OS support, dependency licensing; record as ADR-006
- [x] **[REF-TASK-0012] §7 Interface requirements** — per external system; requires REF-TASK-0005/0006/0007
- [x] **[REF-TASK-0013] §8 Acceptance test strategy** — every FR-XX maps to at least one test category
- [x] **[REF-TASK-0049] Extend §8 Acceptance Test Strategy to FR-27..FR-31 and FR-39..FR-42.** *(Closed 2026-09-09.)* Two categories added — Guidance quality and Interface conformance, the second of which the traceability matrix already named without the strategy defining it — and nine mapping rows. Two further defects surfaced while doing it: four rows carried ✅ against `tests/e2e/` stub files removed when ADR-013 and ADR-017 replaced the lifecycle and seed strategy they encoded, and the assertions that do exist (`test_repository_interface.py`, the IMPL-010 suite) were cited nowhere. Both corrected, and the matrix's category column now matches the strategy row for row.
  `01-acceptance-test-strategy.md` declares that every FR maps to at least one test file and
  covers FR-01..FR-26 plus FR-32 and FR-33. The Study Design Guidance group and the Programmatic
  and Command-Line Access group are both V1 and have no test category, while the traceability
  matrix already fills those rows with categories the strategy does not assign — two SRS documents
  claim coverage a third does not provide. FR-34..FR-38 are `[DEFERRED]` and are correctly absent.

### Interface Contracts & Data Format
- [x] **[REF-TASK-0037] Define public API facade contract** — new `docs/03-technical-contracts/04-public-api-contract.md`
- [x] **[REF-TASK-0023] Repository storage abstraction interface** — `LocalFileRepository` spec satisfying ADR-001; document after IMPL-010 is merged
- [x] **[REF-TASK-0036] LocalFileRepository directory structure** — annotated directory tree for a completed study; notes that layout is an implementation detail, not part of the `Repository` interface; document after IMPL-010
- [x] **[REF-TASK-0041] Decide the Run and Experiment failure model.** *(Closed 2026-09-09 by ADR-027: there is no failure policy in V1.)* FR-12 was already the whole answer — a failed Run is `status="failed"` with a `failure_reason`, the Experiment continues, and both Reports carry the counts. A `skip`/`abort` switch asks the researcher, before any data exists, what to do about something they have not anticipated; its `skip` branch is identical to having no policy, and its `abort` branch discards the Runs that succeeded. A second failure status would require the Runner to classify an exception from third-party code as recoverable or fatal, which it cannot. Resource limits are a property of the machine, not of the experimental design, and putting them in the Study record would make two Runs of one Study on different hardware formally different studies. `Study.on_failure`
  (`skip`/`abort`), `Study.max_workers`, `Run.timeout_s`, `Run.memory_limit_mb`,
  `Experiment.skipped_count`, the Run statuses `skipped` and `aborted` and the Experiment
  statuses `partial` and `aborted` are used across the Experiment Runner and Study Orchestrator
  component groups and in the C4 shared layer. None of them exists in
  any entity schema: `06-run.md` admits `completed`, `failed`, `budget_exhausted`;
  `05-experiment.md` admits `planned`, `running`, `completed`, `failed`; FR-12 requires a failed
  Run to carry `status="failed"` and a non-empty `failure_reason`. A descriptive document may not
  coin them (ADR-012), so either the contracts gain the model or the components lose it.
  `max_workers` is settled already — SRS §1.4 B-01 reserves it for V2 — and must not return.
  *Blocks IMPL-007, IMPL-016.*
- [x] **[REF-TASK-0042] Specify the four Repository methods that carry only a signature.** *(Closed 2026-09-09.)* All four now carry semantics, preconditions, postconditions and exceptions. The larger finding was underneath: `deprecated`, `deprecation_reason` and `superseded_by` were in neither entity schema, although ADR-020 states that the contract already defines them and both implementations write them. Added, together with the supersession rules the model needs (resolvable, same kind, not self, acyclic) and the removal of the `version must be updated on every field change` rule that ADR-020 had superseded. Schema version 0.0.2 → 0.0.3. Implemented in both backends with 20 contract tests.
  `deprecate_algorithm(id, reason, superseded_by)`, `list_experiments()`,
  `list_result_aggregates()` and `list_reports()` in `06-repository-interface.md` have no
  semantics, preconditions, postconditions or exceptions, against the method template the
  cross-cutting contract requires. `deprecate_algorithm` carries the whole supersession model of
  ADR-020, so it is the one that cannot wait. *Blocks IMPL-002 and the IMPL-010 follow-up.*
- [x] **[REF-TASK-0056] Decide where a Report's scope lives.** *(Closed 2026-09-10.)* Added a
  `scope` field to the `Report` entity in `09-report.md`
  (`{ algorithm_instance_ids, problem_instance_ids, budget, repetitions }`, populated from the
  Study/Experiment at generation time), and made `03-report-format-spec.md`'s rendered "Scope
  Statement" section an explicit projection of that field rather than a second value read
  directly from the Study — checked first whether the two would duplicate the same values (they
  would have, since the spec's template already pulled every value it needs from the Study record)
  and closed that risk by making the field the single source both the schema and the render read
  from. Assigned the check to the Limitations Enforcer alongside FR-21 in
  `07-reporting-engine/01-index.md`.
  FR-20's acceptance criterion required "a `scope` field explicitly naming the Algorithm Instance
  IDs and Problem Instance IDs tested"; `09-report.md` had one entity, `Report`, with `type` and
  no `scope`, and no component was assigned the scope-statement check. *Fulfills IMPL-014.*
- [x] **[REF-TASK-0058] Specify the Algorithm Instance registration rules that cannot be
  implemented — closed 2026-09-10 (4 of 4).**
  >
  > **Closed — parameter schema.** "All keys in `hyperparameters` must match the algorithm's
  > declared parameter schema" was cited by five documents and defined by none. Added
  > `Algorithm.get_parameter_schema()` to `03-algorithm-interface.md`, reusing the `SearchSpace`
  > variable-descriptor shape (name/type/lower/upper/choices) plus one addition, `type: "fixed"`,
  > for a hyperparameter with exactly one legal value. Made the Algorithm Interface a 6-method
  > interface — updated `NFR-MODULAR-01`, the algorithm-author tutorial and the acceptance test
  > strategy's UC-02 interface-compliance item accordingly, rather than leaving them to say
  > "five". A wrapper that cannot enumerate a fixed schema (`NevergradAdapter`, forwarding
  > arbitrary kwargs to whichever optimizer it looks up by name) returns `[]` — documented as "no
  > declared constraint", not "no hyperparameters accepted", which is a real, stated loss of a
  > check rather than a silent one.
  >
  > **Closed — `code_reference` resolvability, by ADR-032.** Investigated the conflict before
  > deciding: a live fetch would break registration exactly where ADR-011 already promised the
  > system keeps working — offline HPC systems with no internet access — but a form-only check
  > accepts a syntactically pinned reference pointing at nothing. ADR-032 resolves both: the form
  > check (full SHA or exact pinned version, never a branch/HEAD) is unconditional; a live
  > resolution is attempted when network access exists and rejects a reference confirmed absent,
  > but a resolution attempt that cannot run at all does not block registration — it leaves an
  > informational note in `context` instead.
  >
  > **Closed — `sensitivity_report` observability.** Added `contribution_type`
  > (`"personal"` default, or `"community"`) to `AlgorithmInstance`, making explicit what
  > "submitted via the contribution process" could not otherwise let the Instance Validator
  > observe. `sensitivity_report` is required only when `contribution_type == "community"`. The
  > default favors NFR-USABILITY-01's low-friction path — a researcher registering their own
  > algorithm for private Studies never has to write a sensitivity report unless they say the
  > registration is a community contribution. New UC-02 failure scenario F5.
  >
  > **Closed — `InterfaceViolationError` mechanism.** `register_algorithm()` gained an
  > `implementation: type | None = None` parameter — the Algorithm class itself, passed directly
  > by the caller rather than fetched from `code_reference`. UC-02's own flow already has the
  > Author holding this class in their Python session before calling `register_algorithm()`, so
  > this needs no network fetch or sandboxed import of arbitrary code (which would have
  > contradicted ADR-032's deliberately metadata-only, offline-friendly `code_reference` check).
  > When `implementation` is `None`, no interface check runs — documented as a real, stated loss
  > of a check, the same pattern as the empty `get_parameter_schema()` case. *Fulfills IMPL-002,
  > IMPL-005.*
- [x] **[REF-TASK-0059] Decide how the Limitations Enforcer checks a Report.** *(Closed
  2026-09-10: option C.)* The Limitations Enforcer — an existing, separate component in the C3
  diagram — is the single authoritative post-render check; the "or" in the old text never
  reflected a real choice between it and the Jinja2 templates. Split the four prohibited-output
  bullets by what kind of guarantee each actually is: the ranking-table, best-algorithm-claim and
  unscoped-recommendation bullets are structural, guaranteed by what the templates can generate at
  all (no such block exists to render), not caught after the fact; the mandatory Limitations
  section is a schema presence check against `Report.limitations`. Only the specific-phrase bullet
  is a real text scan, and "or any equivalent" is replaced by a closed, versioned pattern list —
  extending it is now a document change, not a runtime judgment call.
  `03-report-format-spec.md` had required the prohibited-output check "in the Jinja2 template
  **or**" as a post-render scan, which was two different components, and defined the prohibited
  patterns as three example phrases "or any equivalent", which was not a check.
  *Fulfills IMPL-014.*

### Data format — cross-entity rules and schema version
- [x] **[REF-TASK-0038] Cross-entity validation rules** — `01-data-format/12-cross-entity-validation.md` was an empty comment; now defines CV-001..CV-023, each with the point of check and the consequence of violation (reject, warn, flag). These are the checks the Study Orchestrator performs, so the component was not implementable without them
- [x] **[REF-TASK-0039] Declare the initial schema version** — `schema_version` was named in `13-schema-versioning.md` but present in no entity table, and the pointer to where the current version is declared named a file that does not exist. Version set to `0.0.1`, declared in `01-data-format/01-index.md`, field added to the seven entity schemas; stays below `1.0.0` until the V1 release so pre-release changes owe no migration guide
- [x] **[REF-TASK-0051] Decide how a Study is declared exploratory.** *(Closed 2026-09-09 by ADR-029: both, with a consistency rule.)* They are not two spellings of one statement. `study_type` is the declaration and is what waives the diversity floor; `test_type = "none"` is what the hypotheses of such a Study contain, because ADR-021 makes the hypothesis list mandatory and non-empty. Dropping the second puts a false statement in the pre-registration record — a hypothesis naming a test that will not run; dropping the first makes the waiver a derived property rather than a declaration, against ADR-009's own reasoning. New rule `CV-024` requires them to agree at `lock_study()`, which also excludes the mixed Study: a researcher wanting one runs two, which then carry honest separate scope statements. The corpus has two
  incompatible mechanisms and never relates them. `study_type = "exploratory"`, a Study-level
  field, is used by FR-32, FR-33, `04-study.md` (three times, including an explicit "not through
  `test_type`"), cross-entity rule `CV-021`, `01-benchmarking-protocol.md` and ADR-009 lines 181
  and 246. `test_type: "none"`, a per-hypothesis value, is used by FR-31, ADR-021,
  `04-public-api-contract.md`, the Statistical Tester, the first tutorial and ADR-009 line 84 —
  the same ADR, four sections apart. Precedence does not settle it: the conflict is inside the
  SRS, between FR-31 and FR-32/FR-33, which are the same layer. Nor is it obviously one
  statement said twice: `study_type` waives the diversity floor at Study level, `test_type` is a
  claim about one hypothesis, and a Study with one `none` hypothesis and two confirmatory ones
  has no answer under the second. *Found while closing REF-TASK-0044. Blocks IMPL-016,
  IMPL-017a.*
- [x] **[REF-TASK-0057] Decide whether a Performance Record carries `schema_version`.** *(Closed
  2026-09-10: own field.)* Investigated the performance objection before deciding, rather than
  picking on preference: `id` is the closest precedent — high-cardinality, unique per record — and
  ADR-010's own benchmark measured its cost at +8% file size at 150k records, "negligible given the
  9.3× size reduction over JSON Lines." `schema_version` is low-cardinality (one value per Run in
  the overwhelming majority of cases), so its marginal Parquet cost under dictionary encoding is
  smaller than `id`'s already-accepted 8%, not larger. In the uncompressed `.jsonl` primary format
  the added key costs roughly 26 bytes/line — the same order of magnitude the `id` field already
  costs there. The "hundreds of thousands of times" concern is real but of a size this project has
  already measured and accepted for a costlier column. Added `schema_version` to
  `07-performance-record.md`; added the previously-missing `id` column to the Parquet schema table
  in `10-file-formats.md` §3.3 at the same time (ADR-010's own benchmark note said it was in the
  final schema; the column table had omitted it); corrected the `.jsonl` example, which previously
  showed 4 of the (now 10) required fields; updated `13-schema-versioning.md` §6.3 and bumped
  schema version `0.0.3` → `0.0.4` (same shape of bump as REF-TASK-0042's `0.0.2` → `0.0.3`, both
  required-field additions to existing entity schemas).
  Every other entity declared the field; `07-performance-record.md` did not and `10-file-formats.md`
  did not mention it. *Fulfills IMPL-009, IMPL-022.*

### Public API + CLI — facade gaps
- [x] **[REF-TASK-0052] Decide how UC-02 and UC-04 reach registration.** *(Closed 2026-09-10,
  fourth session: option A — the facade gains the two functions.)* Added `cc.register_problem()`
  and `cc.register_algorithm()` to `04-public-api-contract.md`, matching the shape of the
  repository interface's own `register_problem`/`register_algorithm` (which they call
  internally) rather than `create_study()`'s flat-kwargs pattern — Problem/Algorithm Instance
  schemas nest structured sub-objects (`objective`, `evaluation`, `sensitivity_report`) that do
  not decompose cleanly into scalar keyword arguments. Both raise `ValidationError`; registration
  additionally raises `CodeReferenceError` and `InterfaceViolationError`, both added to the
  Exception Hierarchy table. Updated UC-02 and UC-04's sequence diagrams and main flows to name
  the calls. *Trade-off accepted, not yet resolved:* both functions still depend on REF-TASK-0058
  for exactly how `code_reference` resolution and interface-conformance checking are performed —
  adding the facade entry point does not by itself answer that.
  FR-39 requires every V1 use case, UC-01 through UC-06, to be executable through the functions of
  `04-public-api-contract.md` alone. Those thirteen functions included no registration:
  `register_problem()` and `register_algorithm()` existed only on the repository interface, which
  `10-public-api-cli/01-index.md` places outside the public API. *Fulfills IMPL-017.*
- [x] **[REF-TASK-0054] Decide whether `corvus verify` has a facade function.** *(Closed
  2026-09-10, fourth session: option A — added `cc.verify_experiment()`.)* Returns a
  `VerificationReport` (`runs_verified`, `issues: list[VerificationIssue]`) rather than raising on
  found issues — it is a diagnostic read, not an enforcement gate, matching what `02-cli-spec.md`'s
  existing example output already described (run count + per-issue lines). The CLI maps a
  non-empty `issues` list to the already-existing exit code `5`. Checks performed match the
  command's own description: every required PerformanceRecord field present, every ResultAggregate
  consistent with its Run data.
  FR-40 forbade a command whose capability the facade lacks. `corvus verify` checked the integrity
  of a completed Experiment and no facade function did; the mapping table in `02-cli-spec.md` had
  covered the gap by naming `cc.export_raw_data()` with "(internal check)", which is a different
  operation.
- [x] **[REF-TASK-0062] Decide how `StorageError` reaches the facade and the command line.**
  *(Closed 2026-09-10.)* Added `StorageError` (parent `CorvusError`) to the facade's exception
  list in `04-public-api-contract.md` §Exception Hierarchy, raised by `cc.run()` per ADR-027;
  added the missing `StudyNotLockedError` row to `cc.run()`'s own *Raises* table at the same time,
  since it was attributed to `cc.run()` in the Exception Hierarchy table but absent from that
  function's own table; added exit code `6` ("Repository unavailable") to `02-cli-spec.md`
  §Exit codes, the next unused code before the `10` outlier.
  ADR-027 makes an Experiment that cannot proceed end `"failed"` and propagate its error, and the
  Runner contract names `StorageError` as one of the two errors that do so. The facade's list of the
  classes "a caller of the facade can encounter" (`04-public-api-contract.md` §Exception Hierarchy)
  did not include it; the *Raises* table of `cc.run()` listed `EntityNotFoundError` and
  `SeedCollisionError` only, while that same list attributed `StudyNotLockedError` to `cc.run()`;
  and `02-cli-spec.md` §Exit codes had no row for it, which FR-42 requires.
  *Fulfills IMPL-017.*

### Interface contracts — exception taxonomy
- [x] **[REF-TASK-0061] Decide which exceptions the Algorithm Interface raises, and bring the
  Nevergrad interface requirement into the taxonomy.** *(Closed 2026-09-10.)* Adopted the
  candidates the task itself had already reasoned to: `ValidationError` for an unsupported
  variable type in `initialize()`, `IntegrationError` for a missing optional dependency, and a
  new taxonomy member, `PreconditionViolationError` (under `ValidationError`), for the call-order
  violation — extending the taxonomy per the CLAUDE.md rule rather than leaving it a bare Python
  exception. Added `Exceptions` sections to `suggest()`, `observe()` and `initialize()` in
  `03-algorithm-interface.md`; corrected `04-ir-7.3-nevergrad-algorithm.md` §Failure Handling to
  cite the taxonomy names instead of `ImportError`/`RuntimeError`/`ValueError`; updated
  `nevergrad_adapter.py` and `exceptions.py` to match. Found while closing: `02-problem-interface.md`'s
  `evaluate()` already had the identical defect — a bare `RuntimeError` for the same call-order
  shape (`evaluate()` before `reset()`) — which the cross-cutting Error Taxonomy contract
  explicitly forbids ("all exceptions raised by interface implementations MUST belong to this
  hierarchy"); corrected to `PreconditionViolationError` in the same change.
  `06-interface-requirements/04-ir-7.3-nevergrad-algorithm.md`
  §Failure Handling specified `ImportError` when `nevergrad` is not installed, `RuntimeError` when
  `suggest()` or `observe()` is called before `initialize()`, and `ValueError` for an unsupported
  variable type — three classes outside the ADR-015 taxonomy, from which every interface
  implementation must raise. `nevergrad_adapter.py` raised exactly those three. *Fulfills
  IMPL-004; the IMPL-025 prototype adapter now follows the decision.*

### MANIFESTO
- [x] **[REF-TASK-0032] Reconcile anti-pattern numbering and add to MANIFESTO** — add Anti-patterns section; resolve missing AP-2; update SRS §6 references from C1 to MANIFESTO

### Architecture — post-implementation specs
- [x] **[REF-TASK-0033] Specify CLI experience** — synopsis, arguments, example terminal output, exit codes for all `corvus` commands; document from working IMPL-017
- [x] **[REF-TASK-0034] Specify report output format** — Practitioner and Researcher report sections, mandatory visualizations, audience language; document from working IMPL-014/015
- [x] **[REF-TASK-0035] Add competitive differentiation statement to SRS §2** — 3–6 sentences grounded in MANIFESTO principles; frames Corvus Corone as complementary to COCO/Nevergrad/IOHprofiler
- [x] **[REF-TASK-0046] Record the exception ADR-016, ADR-018 and ADR-019 make to ADR-012.** *(Closed 2026-09-09 by ADR-026.)* Amend rather than promote: moving the three surfaces into the contracts would separate each definition from the explanation that makes it a decision, which is clearest for `VIZ-L1-NN` — the identifiers exist to name the four charts Level 1 requires, and the requirement is the section they would be moved out of. Turned out to be three exceptions, not two: `02-statistical-methodology.md` defines the `VIZ-L1-NN` identifiers and no contract mentions them.
  ADR-012 states that C2/C3/C4 are descriptive and may cite but never coin, and `docs/README.md`
  repeats it: `03-technical-contracts/` is the only place that defines identifiers, signatures,
  field names, enumeration values and error classes. ADR-016 then makes `02-cli-spec.md`, a C2
  document, the authority for command names, options, error-message format and exit codes; ADR-018
  and ADR-019 lean on `03-report-format-spec.md` the same way. The later ADR wins, so the exception
  is real — it is written down nowhere, which means a reader applying ADR-012 literally concludes
  the CLI spec is illegal. Either promote those surfaces into the contracts, or amend the
  precedence rule to name the exception.

### Governance and community documentation
- [x] **[REF-TASK-0048] Write the deprecation policy; mark the rest of the governance document deferred.** *(Closed 2026-09-09.)* §3 is written, because ADR-020 rests the entire identity model of the system on it. The other five sections stay empty and now say so, each with the reason: §1 and §2 would restate decisions already recorded elsewhere; §4 depends on infrastructure that does not exist; §5's code licence is settled by ADR-022 and only the **data** licence is open; §6 cannot be written by one author, because a governance model written alone governs nobody. The two requirements that cited §5 as though it stated the licence policy now point at ADR-022 and CONST-TECH. The seven empty sections of the contribution guide got the same treatment — §2 is a real gap, since UC-04 names that document as the contribution process. All six sections —
  artifact types and versioning schemes, dependency tracking, deprecation policy, long-term
  storage, licensing, governance model — have headings and no content. NFR-REPRO-01, FR-03, FR-26,
  CONST-COM and four GLOSSARY entries cite it, including *Schema Version*, which points at "§1–2".
  ADR-020 rests its entity-identity model on a deprecation policy that is not written down. Same
  document family: `01-contribution-guide.md` §2 and §4–§8 are empty, and
  `06-tutorials/01-cmd-first-study.md` is a skeleton, which NFR-USABILITY-01 and the use-case
  acceptance criterion both depend on.

### Architecture — implementability measurement
- [x] **[REF-TASK-0063] Take the binding measurement, and read the layers this audit left unread.**
  *(Closed 2026-09-10, third session.)* Re-measured all four named components plus the Execution
  Coordinator (see "Eighth measurement" in Current State), and read every remaining unread SRS
  layer: UC-03, UC-06 through UC-11, IR §7.4/§7.5, the constraints, and the two remaining NFRs.
  Found and fixed while reading: UC-10 and UC-11 both claimed "no existing FR yet" when FR-37 and
  FR-38 (written specifically to close that gap) already existed and cited them by name;
  CONST-TECH-06 cited only ADR-006, whose licensing clauses ADR-022 already supersedes, though the
  constraint's own content already matched ADR-022; `06-interface-requirements/05-ir-7.4-hpc-cloud.md`
  cited a "Milestone 1 or 2" that does not exist in `ROADMAP.md`'s named-milestone scheme. Found
  and left open, filed as REF-TASK-0068: three Learner-actor use cases (UC-08, UC-10, UC-11) each
  coin a participant name in their sequence diagram — "Algorithm Help Module", "Genealogy Module",
  "Interpretation Support" — that appears nowhere else in `docs/`: no matching C2/C3 component, no
  GLOSSARY entry.
  The post-repair figures of the sixth measurement are self-assessed (see Current State). A separate
  session working from the revised audit brief should re-measure the Limitations Enforcer, the Loss
  Auditor, the Instance Validator and the Statistical Tester; measure the Execution Coordinator,
  whose 13 from the fourth pass was never re-measured; and read the C1 layer, the use cases other
  than UC-05, the non-functional requirements and the interface requirements other than §7.3. The
  first contact with those layers produced REF-TASK-0061 and corrections to UC-05 and FR-03. Leads
  that were found and not checked: FR-09 and the acceptance strategy derive seeds from
  `seed_strategy` where ADR-017 derives them from `root_seed`; and
  `06-tutorials/02-researcher-design-and-execute-study.md` shows `cc.export_raw_data()` writing a
  directory of several files, where the contract returns the path of one file.
  >
  > **Partially addressed 2026-09-10 (second session, independent binding measurement).** Both
  > leads were checked and confirmed (FR-09 fixed — see below — and the `export_raw_data()`
  > directory-vs-file mismatch confirmed still open, not yet fixed). C1, the non-functional
  > requirements, and UC-02/UC-04 were read. The binding measurement was taken on **three
  > components no earlier audit had measured** (Performance Record Reader, Response Mapper,
  > Instance Validator for Problem Repository — see REF-TASK-0065..0067) rather than a
  > re-measurement of the four named here, because widening the sample outranked repeating it.
  > **Still not done:** re-measuring the Limitations Enforcer, the Loss Auditor, the Instance
  > Validator (Algorithm Registry) and the Statistical Tester; measuring the Execution
  > Coordinator; reading the use cases other than UC-01/UC-02/UC-04/UC-05, the interface
  > requirements other than §7.1/§7.3, and the constraints.

---

## Milestone: V1 Methodology — Statistics & Metrics
> Scientific methodology: ECDF_AREA formalization, statistical test selection, diversity requirements, sensitivity documentation.

- [x] **[REF-TASK-0016] ANYTIME-ECDF_AREA computation procedure** — exact normalization (ADR-007: empirical min/max; integration domain settled by ADR-024) and aggregation across problems
- [x] **[REF-TASK-0017] TIME-EVALUATIONS_TO_TARGET Standard Reporting Set decision** — weigh pre-specification burden vs. efficiency metric value; create ADR
- [x] **[REF-TASK-0020] Statistical test selection procedure** — decision tree: Wilcoxon (2 algorithms) vs Kruskal-Wallis + Holm-Bonferroni (>2); document in `02-statistical-methodology.md §3`
- [x] **[REF-TASK-0021] Problem instance diversity minimum requirements** — quantitative floor, recorded as ADR-009 D-1..D-3: ≥5 instances, ≥2 dimensionality ranges, ≥1 stochastic + ≥1 deterministic
- [x] **[REF-TASK-0022] Algorithm sensitivity documentation format** — `SensitivityReport` schema field in `AlgorithmInstance`; requires `docs/03-technical-contracts/01-data-format/03-algorithm-instance.md`
- [x] **[REF-TASK-0019] Level 1 required visualizations** — mandatory EDA set (boxplot, convergence curves, ECDF, violin); document in `02-statistical-methodology.md §2`
- [x] **[REF-TASK-0015] Metric implementation references** — link each metric definition to `corvus_corone/analysis/metrics.py`; fulfilled as part of IMPL-011
- [ ] **[REF-TASK-0014] Metric taxonomy extensions** *(Post-V1)* — new metrics after first real studies
- [ ] **[REF-TASK-0018] Research question archetypes** *(Post-V1)* — Metric Selection Guide additions from real study patterns
- [x] **[REF-TASK-0043] Write §4, §5 and §6 of `02-statistical-methodology.md`.** *(Closed 2026-09-09.)* Level 3 answers whether a detected difference is worth anything, which with 30 repetitions on 5 problems is a different question from whether it is detectable. Cliff's delta everywhere, including the post-hoc comparisons §3.5.1 had assigned to rank-biserial: a Report carrying two effect-size measures on two interpretation scales asks its reader to hold both, and half those readers are Practitioners. Thresholds from Romano et al. (2006), recorded in `papers/README.md` and labelled in the document as conventions rather than measurements. §5 states that curves are read from `best_so_far` and never from `objective_value`, and that testing at several budgets is testing several hypotheses. §6 makes the bootstrap interval around the median the default, for the same reason §3 uses rank tests. Found while writing: `AnalysisIncompleteError`, cited by FR-15 and NFR-STAT-01, was in no taxonomy — added, per the CLAUDE.md rule that a missing member extends the taxonomy rather than being invented at the call site. All three are
  headings whose entire body is an HTML comment: §4 Level 3 Practical Significance, §5 Anytime
  Analysis, §6 Uncertainty Reporting. They are cited as if written by `05-analyzer-interface.md`
  (Cliff's delta → §4), ADR-007 (→ §5), FR-15, NFR-STAT-01, `03-report-format-spec.md` and four
  GLOSSARY entries. The blocking sub-decisions: the interpretation thresholds for Cliff's delta,
  which exist nowhere in the corpus; and whether post-hoc pairwise comparisons report Cliff's
  delta (§4, the Statistical Tester page) or rank-biserial correlation (§3.5.1) — the two sections
  disagree. *Blocks IMPL-012, IMPL-013.*
- [x] **[REF-TASK-0044] Decide whether the parametric branch of §3.3 is in V1.** *(Closed 2026-09-09: it is not.)* The guard was never satisfiable — confirming normality needs a positive Level 1 result, the guard itself said `n < 30 → assume non-normal`, and an ADR-009-compliant Study gives the paired test five per-problem differences, on which Shapiro-Wilk has almost no power to reject. Taking that as permission was the inference the section warned against two paragraphs below the tree that offered it. §3.7's default α went with it: FR-28 forbids a silent default on a parameter with methodological consequences, and 0.05 is now the recommendation a researcher still has to write down. Post-V1 the branch needs three contracted `test_type` values, Cohen's d in §4, and an ADR stating when the guard opens. The test
  selection tree offers paired t-test, repeated-measures ANOVA and Tukey HSD alongside the
  non-parametric path; the Statistical Tester page states the tree "has exactly these two entries"
  and admits only Wilcoxon and Kruskal-Wallis. The names `paired_t_test`, `rm_anova` and
  `tukey_hsd` appear in no contract, so `Study.pre_registered_hypotheses.test_type` cannot express
  them. Either the tree loses the branch or the taxonomy gains the names. Related: §3.7 sets a
  default α of 0.05, which FR-28 forbids for a parameter with methodological consequences, while
  the Statistical Tester page already refuses that default — one of the two is wrong.
  *Blocks IMPL-012.*
- [x] **[REF-TASK-0055] Name the adjusted p-value once, and give `StatisticalTestResult` one
  shape.** *(Closed 2026-09-10: option C — split rather than merge.)*
  >
  > **Naming closed 2026-09-10.** FR-16's acceptance criterion called it `adjusted_p_value`,
  > `05-analyzer-interface.md` defines `p_value_adjusted`, `02-statistical-methodology.md` §3.9
  > listed `corrected_p_value`. ADR-026 makes the methodology authoritative for procedures, not
  > field names, so the contract's `p_value_adjusted` governs; FR-16 and §3.9 are corrected to
  > it.
  >
  > **Field-set decision closed.** The six fields §3.9 wanted and the contract lacked
  > (`hypothesis_id`, `n_problems`, `n_runs_per_algorithm`, `test_statistic`, `alpha`, `reject`)
  > were never one homogeneous group — `test_statistic` is a raw output of the test itself and now
  > joins `StatisticalTestResult` in `05-analyzer-interface.md`; the other five need
  > Study/ResultAggregate context `Analyzer.compare()` has no reason to receive. Rather than
  > widen the math result to carry reporting context, §3.9 now defines a second, explicitly
  > report-level type, `HypothesisTestSummary`, that the Reporting Engine constructs per
  > pre-registered hypothesis by pairing a `StatisticalTestResult` with that context. `effect_size`
  > stays split (`effect_size`/`effect_size_measure`) rather than nested, since that is now purely
  > the contract's shape with nothing left disagreeing; `conclusion_scope` is read from
  > `StatisticalTestResult.conclusion_scope`, not recomposed. *Fulfills IMPL-012, IMPL-014.*

---

## Milestone: V1 Interoperability — Ecosystem Integration
> COCO, Nevergrad, IOHprofiler format mappings. Spike required before implementation.

- [x] **[REF-TASK-0004] Algorithm Author tutorial** — wrap Optuna sampler in ≤ 15 lines; interface acceptance test
- [x] **[REF-TASK-0005] COCO format mapping** *(spike first)* — map Corvus entities to COCO `.info`/`.dat`/`.tdat`; document data loss; round-trip test
- [x] **[REF-TASK-0006] Nevergrad adapter pattern** *(spike first)* — generic `NevergradAdapter`; tutorial; `docs/03-technical-contracts/01-data-format/10-file-formats.md` mapping
- [x] **[REF-TASK-0007] IOHprofiler export format mapping** — `.dat` export + `.meta.json` sidecar for unsupported fields; full spec + round-trip test
- [x] **[REF-TASK-0053] Write the Ecosystem Bridge interface contract, and decide its facade
  function.** *(Closed 2026-09-10, fourth session: option B — two dedicated functions, internally
  dispatching per format.)* Added §7 to `02-interface-contracts/` — a new
  `08-ecosystem-bridge-interface.md` — and two facade functions,
  `cc.preview_export(experiment_id, format) → ExportPreview` (computes the manifest, writes
  nothing) and `cc.export(experiment_id, format, overrides=...) → ExportResult` (writes the file).
  Two calls rather than one because UC-06's flow already specified them as two steps — manifest
  shown, then confirmation — before this task existed; one function doing both would have
  collapsed a decision the SRS layer had already made. Resolved the Loss Auditor's open questions:
  `ManifestItem{key, severity, blocks_export, description}` is the manifest item type;
  `blocks_export` is a per-item property added to the `11-interoperability-mappings.md` tables,
  not derived from severity (`LOSS-COCO-01` critical/non-blocking, `LOSS-COCO-05`
  critical/blocking — the only blocking item across all three formats); "losses accepted" is the
  `overrides: dict[str, Any]` parameter, keyed by manifest item key; `LOSS-COCO-05`'s override is
  `overrides["LOSS-COCO-05"]`, a `{choice: integer_code}` encoding per categorical variable;
  withdrawn items need no special handling, since a withdrawn item's condition is `"never"` by
  definition and cannot appear in a computed manifest. UC-02/UC-04's registration functions
  already applied this session's own convention (structured `dict` parameter, not flat kwargs, for
  entities with nested sub-objects); `cc.export()`'s `overrides` follows the same pattern for the
  same reason. *Fulfills IMPL-024 and IMPL-017; the IMPL-023 prototype was built without this contract
  and should be checked against it.*

---

## Milestone: V1 Infrastructure — ADRs & Technical Constraints

- [x] **[REF-TASK-0024] Bulk PerformanceRecord storage format decision** *(spike first)* — benchmark JSON vs Parquet vs HDF5 at 150 k records; recorded as ADR-010
- [x] **[REF-TASK-0045] Reconcile the ADR-010 Parquet column table with ADR-023.** *(Closed 2026-09-09 by ADR-025.)* The hole was in the ADR practice rather than in either ADR: the rule said a closed ADR is superseded, never edited, and had no form for superseding *part* of one. ADR-006 had improvised a Status-line clause and ADR-023 had done nothing, which is what an unwritten convention produces. ADR-025 makes the ADR-006 form the rule and applies it. `pyarrow` stays undeclared until IMPL-022 — adding an unused runtime dependency so a file agrees with a document is the wrong direction of fit, and the obligation sits where the import appears. ADR-010 lists
  the bulk-format columns and predates the split of the value field, so it has `objective_value`
  and no `best_so_far`. ADR-023 added the field and did not list ADR-010 among the documents it
  corrects. `10-file-formats.md` now carries the column with a note; the ADR pair still needs a
  superseding record so the next reader is not left comparing two accepted ADRs. Same class of
  defect: ADR-009 and ADR-023 both cited cross-entity rules under a `CEV-` prefix that no rule
  uses (the contract defines `CV-001`..`CV-023`); both citations were corrected in place, and
  `check_docs.py` does not check this identifier family. *Blocks IMPL-022.*
- [x] **[REF-TASK-0047] Decide how Corvus Pilot V3 stays on the right side of AP-4 and AP-7.** *(Closed 2026-09-09 by ADR-030.)* Two rules. The Pilot proposes and never commits, with the boundary at `cc.lock_study()` — a call rather than an intention, so conformance is visible in a call graph. And every output carries its own grounds for rejection, which is what AP-4 actually asks for: not that a conclusion be explainable, but that it be contestable, which needs the inputs, the intermediates and the rule being applied. Decided before Phase 3a rather than during it, because the alternative is the pattern that produced the C3 layer — a design spelled out before anyone checked whether it was allowed to exist.
  AP-7 rejects automated algorithm selection as a substitute for researcher judgement; AP-4
  rejects analysis pipelines that cannot be independently inspected. IMPL-037 generates hypotheses
  with an LLM, IMPL-041 runs an autonomous research cycle on a weekly cron, IMPL-035 returns a
  calibrated prediction, IMPL-026 has an LLM judge study designs against the MANIFESTO. IMPL-039
  is a safety module against runaway resource use, which answers a different question. Nothing in
  the corpus reconciles the two, and the reconciliation is a decision, not an omission.
  *Post-V1, but the answer shapes IMPL-028 onwards.*
- [x] **[REF-TASK-0050] Decide what happens to the C3 and C4 layers.** *(Closed 2026-09-09 by ADR-028: consolidate.)* 61 documents removed, 11 written. The deciding evidence was that the gate structurally cannot check what the layer got wrong — field names and enumeration values are two of the four ADR-012 categories `check_docs.py` does not enforce — and that nothing else could either, because the code the layer describes does not exist. The 2026-09-09 repair pass demonstrated the failure mode while repairing: a correct traceability footnote appended below an unchanged body three paragraphs from the statement it contradicted. ADR-012 considered deleting
  `05-c4-level4-code/` and consolidating the 45 C3 component files into eleven, and deferred it as
  "a separate, independent decision rather than a repair". The 2026-09-09 audit is evidence for
  taking it: every finding of the class "the descriptive layer invented vocabulary" came from
  these two layers, `check_docs.py` enforces three of the seven categories ADR-012 names, and the
  layers describe a library whose core has no code, so nothing can falsify them. Three options,
  all defensible: consolidate to eleven decomposition-only indexes; keep them and close
  REF-TASK-0041 first so the vocabulary exists; or mark the layer `allow-undefined` and stop
  implying it is checked. Choosing none of the three is what produced the 2026-09-09 defect where
  a correct traceability footnote was appended below an uncorrected document body.
- [x] **[REF-TASK-0060] Record what later ADRs reversed in ADR-009's Enforcement section.**
  *(Closed 2026-09-10, second session, by ADR-031.)* ADR-009 §Enforcement raises
  `DiversityValidationError`, validates at "Study plan submission" after which "the Study is not
  persisted", and re-validates at Experiment start in case a Problem Instance's `noise_level` "was
  corrected". Three later decisions reversed all three clauses: ADR-015 made the exception
  taxonomy exclusive and it has no such class; ADR-013 persists a Study as a draft and checks it at
  `lock_study()`, which `CV-021` implements; ADR-020 makes a Problem Instance immutable, so there
  is nothing to re-check. None of the three names the clause, and ADR-009's Status line said only
  "Accepted" — the gap ADR-025 exists to close, and closed on behalf of an accepted ADR for
  ADR-010 alone. `01-benchmarking-protocol.md` had repeated the class name and now follows the
  taxonomy. Recording a supersession on behalf of ADRs that are already accepted is a decision
  ADR-025 took once, for one case; ADR-031 applies the same convention here, supplies the missing
  Related Documents rows on behalf of ADR-013/015/020, and updates ADR-009's Status line.
  *Found by an experimental widening of the vocabulary gate to `04-scientific-practice/`.*

---

## IMPL Phase 0 — Project Setup
> Monorepo initialization. Must complete before any implementation task.

- [x] **`[IMPL-000]`** Setup monorepo: uv workspace, `pyproject.toml` (corvus_corone + corvus_corone_pilot), GitHub Actions CI matrix (ubuntu + macos × Python 3.10/3.11/3.12) · *Refs: ADR-006, REF-TASK-0011*

---

## IMPL Phase 1 — corvus_corone Library
> Core library: Problem/Algorithm interfaces, Runner, Storage, Analysis, Reporting, Orchestrator, Public API.
>
> Entries corrected 2026-12-28: they dated from before ADR-013..ADR-033 and named mechanisms those
> decisions replaced. Requirements and tests of each task are in its GitHub issue; behaviour is
> specified in `03-technical-contracts/`.

- [ ] **`[IMPL-001]`** Problem Interface — `problems/base.py` · *Part of IMPL-002* · *Depends on: REF-TASK-0071, REF-TASK-0072*
- [ ] **`[IMPL-002]`** Two problem types — `problems/registry.py`: registration through `cc.register_problem()`, fields checked by type, data loading with change detection, evaluation on the problem side; test answers never reach the algorithm. Includes IMPL-001 and IMPL-003 · *Depends on: REF-TASK-0072, REF-TASK-0073, REF-TASK-0078, IMPL-010*
- [ ] **`[IMPL-003]`** Search space variable types — `problems/search_space.py`: `ContinuousVariable`, `IntegerVariable`, `CategoricalVariable` · *Part of IMPL-002* · *Depends on: REF-TASK-0071*
- [ ] **`[IMPL-004]`** Algorithm Interface — `algorithms/base.py`: `initialize`, `suggest`, `observe` · *Part of IMPL-005* · *Depends on: REF-TASK-0073*
- [ ] **`[IMPL-005]`** Algorithm registration and loading — `algorithms/registry.py`, `algorithms/random_search.py`: registration through `cc.register_algorithm()`, a running algorithm rebuilt from its entry, a stored copy of code that comes from a local file, detection of changed code. Includes IMPL-004 · *Depends on: REF-TASK-0073, REF-TASK-0078, IMPL-010*
- [ ] **`[IMPL-006]`** Optuna TPE adapter — `algorithms/adapters/optuna_adapter.py` in ≤ 15 lines; tutorial `docs/06-tutorials/04-algorithm-author-onboarding.md` · *Fulfills: REF-TASK-0004*
- [ ] **`[IMPL-007]`** Sequential Experiment Runner — `runner/runner.py`, `runner/seed_manager.py`: one loop for both problem types, seeds from `root_seed` (ADR-017), records per ADR-002 and ADR-023. Process isolation (FR-11) is IMPL-051. Includes IMPL-008 · *Depends on: REF-TASK-0077, IMPL-002, IMPL-005, IMPL-050, IMPL-051, IMPL-059*
- [ ] **`[IMPL-008]`** Seed Manager — `runner/seed_manager.py`: seeds spawned from `SeedSequence(root_seed)` in run-plan order (ADR-017) · *Part of IMPL-007*
- [ ] **`[IMPL-009]`** Data entities — `entities.py`: every entity of the data format contract · *Part of IMPL-010* · *Depends on: REF-TASK-0076, REF-TASK-0077*
- [ ] **`[IMPL-010]`** Data records and local storage — `entities.py`, `repository/`: identical round trip, invalid data rejected on write, one contract test suite for both backends. Includes IMPL-009 and IMPL-009a · *Fulfills: REF-TASK-0023* · *Prototype with tests exists in `packages/`; production implementation not started* · *Depends on: REF-TASK-0076, REF-TASK-0077, REF-TASK-0078, IMPL-049*
- [ ] **`[IMPL-011]`** Metrics and result summaries — `analysis/metrics.py`: the mandatory metrics of each problem type, with spread and the count of successful and failed runs; implementation refs added to `03-metric-taxonomy/01-index.md` · *Fulfills: REF-TASK-0015* · *Depends on: REF-TASK-0074, IMPL-052*
- [ ] **`[IMPL-012]`** Significance testing, correction and effect sizes — `analysis/statistical.py`: the procedure the methodology gives after REF-TASK-0075, including the case of too few problems; results checked against a second library · *Fulfills: REF-TASK-0020* · *Depends on: REF-TASK-0075, IMPL-011*
- [ ] **`[IMPL-013]`** Anytime performance — `analysis/anytime.py`: progress curves, ECDF and `ANYTIME-ECDF_AREA` (normalization per ADR-007, integration domain per ADR-024, LOCF over `best_so_far` per ADR-003 and ADR-023). Includes IMPL-013a. IOHprofiler export is IMPL-023 · *Fulfills: REF-TASK-0016* · *Proposed for after V1; do not start before REF-TASK-0069 and REF-TASK-0074 decide. HPO steps are recorded in V1 regardless, so curves can be computed later from V1 data* · *Depends on: REF-TASK-0069, REF-TASK-0074, IMPL-007*
- [ ] **`[IMPL-014]`** Basic study report — `reporting/reports.py`: one HTML report for the researcher with results, deviations and limitations, and no ranking; the number of Reports in V1 is decided by REF-TASK-0069 · *Depends on: REF-TASK-0069, REF-TASK-0077, IMPL-012, IMPL-054*
- [ ] **`[IMPL-015]`** Report visualizations — `reporting/visualizations.py`: VIZ-L1-01 to VIZ-L1-04 as `02-statistical-methodology.md` §2.1 and ADR-018 define them · *Proposed for after V1; do not start before REF-TASK-0069 decides which visualizations V1 requires. The V1 report (IMPL-014) uses tables until then* · *Depends on: REF-TASK-0069, IMPL-013, IMPL-014*
- [ ] **`[IMPL-016]`** Integration behind the Python API — `api.py`, `orchestrator.py`: the whole path from plan to report for both problem types, a public surface equal to the contract (FR-39), and a wheel that can be imported after installation · *Refs: REF-TASK-0021* · *Depends on: IMPL-014, IMPL-059*
- [ ] **`[IMPL-017]`** Command-line interface — `cli.py`: `corvus run`, `list-problems`, `list-algorithms`, `report`, `verify` and `export` as `02-cli-spec.md` defines them (ADR-016), each calling a facade function · *Refs: REF-TASK-0004, NFR-MODULAR-01* · *Depends on: IMPL-049, IMPL-016*
- [ ] **`[IMPL-049]`** Review process for AI-written code — checklist, marking and review by a second person, for the code of Corvus Corone itself · *Depends on: nothing*
- [ ] **`[IMPL-050]`** Conformance check before execution — `conformance.py`: compares the plan with hardware, libraries, code and data; a mismatch blocks the start before any run · *Depends on: REF-TASK-0078, IMPL-017a*
- [ ] **`[IMPL-051]`** Process isolation — `runner/isolation.py`: every run in its own process (FR-11), crashes detected and recorded, on Linux, macOS and Windows · *Depends on: REF-TASK-0073, IMPL-049*
- [ ] **`[IMPL-052]`** Budget enforcement and failed runs — no algorithm takes more steps than planned; a failed run keeps its cause and time; one meaning of `budget_exhausted` · *Depends on: REF-TASK-0077, REF-TASK-0078, IMPL-007, IMPL-060*
- [ ] **`[IMPL-053]`** Short trial run — `runner/trial.py`: each algorithm is tried briefly, its result is not shown, and trial data stays out of the analysis · *Depends on: REF-TASK-0077, IMPL-007, IMPL-052*
- [ ] **`[IMPL-054]`** Conformance check after execution — `conformance.py`: lists deviations from the plan as facts, without judging the study · *Depends on: REF-TASK-0077, REF-TASK-0078, IMPL-050, IMPL-052*
- [ ] **`[IMPL-055]`** Raw data export — `export/raw_data.py`: all runs, including failed ones, in JSON and CSV (FR-22) · *Depends on: IMPL-052*
- [ ] **`[IMPL-056]`** End-to-end and reproducibility tests — the whole path for both problem types, and two identical runs of the same plan (NFR-REPRO-01) · *Depends on: IMPL-016, IMPL-061*
- [ ] **`[IMPL-057]`** Seeded-fault evaluation — one command runs every case of the catalogue and tables what was detected, missed or falsely reported · *Depends on: REF-TASK-0078, IMPL-016, IMPL-061*
- [ ] **`[IMPL-058]`** User documentation and worked example — a guide from installation to report, with its code and commands run in the tests · *Depends on: REF-TASK-0079, IMPL-016, IMPL-017*
- [ ] **`[IMPL-059]`** Minimal path from plan to result — one script that runs in CI and exposes errors between components early · *Depends on: IMPL-010, IMPL-051*
- [ ] **`[IMPL-060]`** Time limit — `runner/time_limit.py`: a run that exceeds the limit from the plan is stopped and the others continue · *Depends on: REF-TASK-0076, REF-TASK-0078, IMPL-051*
- [ ] **`[IMPL-061]`** Stopping child processes — `runner/process_tree.py`: processes started by an algorithm are stopped with it · *Depends on: REF-TASK-0078, IMPL-060*

---

## IMPL Phase 2 — Repo Closure
> ADRs, bulk storage after spike, ecosystem bridges (IOHprofiler/COCO/Nevergrad), LLM tools.

- [ ] **`[IMPL-017a]`** Study design guidance — FR-27..FR-31: `lock_study()` reports every unresolved decision at once with its consequence; `sampling_strategy` becomes required, `root_seed` is chosen automatically at this call (`seed_strategy` retracted, REF-TASK-0064); every validation message names the rule it enforces; the ADR-009 diversity floor is checked with the exploratory escape hatch · *Fulfills: FR-27, FR-28, FR-29, FR-30, FR-31; acceptance criterion in NFR-USABILITY-01* · *Depends on: REF-TASK-0076, REF-TASK-0078, IMPL-002, IMPL-005, IMPL-010*
- [ ] **`[IMPL-009a]`** PerformanceRecord carries `best_so_far` alongside `objective_value`; the Runner maintains the running best; anytime reconstruction reads `best_so_far` · *Fulfills: ADR-023* · *The record field is part of IMPL-010, the running best of IMPL-007* · *Part of IMPL-010*
- [ ] **`[IMPL-013a]`** ECDF_AREA integrates over the full Budget; the reference case asserts `0.4375` · *Fulfills: ADR-024* · *Part of IMPL-013*
- [ ] **`[IMPL-018]`** Publish the V1 release — tagged version, `CHANGELOG`, known limitations, installation with `pip`, closed pre-launch checklist and a recorded review of every change. The technical constraints this entry first described (ADR-006, ADR-022: Python 3.10, AGPL-3.0-or-later) are already in `pyproject.toml` · *Fulfills: REF-TASK-0011* · *Depends on: REF-TASK-0079, REF-TASK-0080, IMPL-017, IMPL-049, IMPL-056, IMPL-057, IMPL-058*
- [ ] **`[IMPL-019]`** ADR-007 + ADR-008: ECDF_AREA normalization (empirical min/max, limitations documented) + Standard Reporting Set definition; update `03-metric-taxonomy/01-index.md §3` · *Fulfills: REF-TASK-0016, REF-TASK-0017*
- [ ] **`[IMPL-020]`** ADR-009 + 02-statistical-methodology.md: diversity requirements (≥5 problems, ≥2 dimensionality ranges); Level 1 VIZ-L1-01..03 spec in §2; test decision tree in §3, whose branch for more than two algorithms is reopened by REF-TASK-0075 · *Fulfills: REF-TASK-0019, REF-TASK-0020, REF-TASK-0021*
- [ ] **`[IMPL-021]`** Sensitivity documentation — `SensitivityReport(BaseModel)` in `entities.py`, `docs/03-technical-contracts/01-data-format/03-algorithm-instance.md`, `01-contribution-guide.md §2` · *Fulfills: REF-TASK-0022*
- [ ] **`[IMPL-022]`** Bulk PerformanceRecord storage — ADR-010 (decided from benchmark evidence); `LocalFileRepository.save_bulk_records()`; round-trip test · *Fulfills: REF-TASK-0024*
- [ ] **`[IMPL-023]`** IOHprofiler bridge — `bridge/iohprofiler.py`: full `.dat` export + `.meta.json` sidecar (seed, run_id, wall_time); round-trip test; `docs/03-technical-contracts/01-data-format/10-file-formats.md` mapping table · *Fulfills: REF-TASK-0007* · *Prototype with tests exists in `packages/` as `export/ioh_exporter.py`; production implementation not started*
- [ ] **`[IMPL-024]`** COCO bridge — `bridge/coco_exporter.py`; continuous-only warning; `docs/03-technical-contracts/01-data-format/10-file-formats.md` mapping with documented data loss · *Fulfills: REF-TASK-0005*
- [ ] **`[IMPL-025]`** Nevergrad adapter — `algorithms/adapters/nevergrad_adapter.py`; `ng.p.Dict` → `SearchSpace`; tutorial; `docs/03-technical-contracts/01-data-format/10-file-formats.md` mapping · *Fulfills: REF-TASK-0006* · *Prototype exists in `packages/`, without automated tests; production implementation not started*
- [ ] **`[IMPL-026]`** LLM-as-judge — `analysis/llm_judge.py`: `ManifestoReview` Pydantic model, `StudyDesignJudge.review()`, Ollama structured output; optional `corvus-corone[llm]` extra
- [ ] **`[IMPL-027]`** RAG over `papers/` — `papers_rag.py`: FAISS index, `PapersRAG.why(metric_id)` via Ollama; optional `corvus-corone[rag]` extra; references Bartz-Beielstein 2020

---

## IMPL Phase 3a — Pilot V2 Researcher
> **Constrained by ADR-030.** Every capability in this phase and in 3b proposes and never
> commits: none may call `cc.lock_study()`, and each output ships the material a researcher
> needs to reject it. IMPL-035 loses its confidence gate and IMPL-041 becomes a proposal queue
> rather than an autonomous programme. No component may name one algorithm as the one to use —
> AP-7 and CONST-SCI-01, unchanged.
> corvus_corone_pilot V2: MCP server, ReAct agent, LangGraph graph, ML foundations, multi-agent system, MLflow tracking.

- [ ] **`[IMPL-028]`** Pilot setup — `corvus_corone_pilot/pyproject.toml` (langgraph, mcp, langchain-ollama, mlflow, xgboost, shap, dvc); uv workspace root updated; CI extended
- [ ] **`[IMPL-029]`** MCP Server — `v2_researcher/mcp_server.py`: `run_study`, `list_problems`, `list_algorithms`, `get_study_results`, `get_algorithm_properties` exposed via `@app.tool()`
- [ ] **`[IMPL-030]`** ReAct agent demo — `v2_researcher/agents/react_demo.py`: manual Thought-Action-Observation loop (~30 lines), `max_steps` circuit breaker, Ollama `tools` parameter
- [ ] **`[IMPL-031]`** LangGraph graph — `v2_researcher/graph.py`: `StudyState(TypedDict)`, nodes (plan → validate → execute → analyze), `interrupt_before=["execute_study"]`, `MemorySaver` checkpointing
- [ ] **`[IMPL-032]`** ML foundations: autograd — `ml_foundations/autograd.py`: `Value` class, operators, `backward()` topological sort, `SimpleNN` (NumPy)
- [ ] **`[IMPL-033]`** ML foundations: surrogate — `ml_foundations/surrogate.py`: `GaussianProcess` (RBF kernel, fit, predict), UCB acquisition, mini Bayesian optimization loop
- [ ] **`[IMPL-034]`** Multi-agent system — `agents/planner.py`, `agents/executor.py`, `agents/analyst.py`; LangGraph supervisor routing; shared `StudyState`; integration test end-to-end
- [ ] **`[IMPL-035]`** ML foundations: predictor — `ml_foundations/predictor.py`: `GradientBoosting` from scratch, `CalibratedPredictor` (XGBoost + isotonic regression), SHAP explanations; returns `None` when confidence < 0.6
- [ ] **`[IMPL-036]`** V2 finalization — `v2_researcher/cli.py` (`corvus-pilot run -q "..." [--auto-approve] [--thread-id]`), `v2_researcher/tracking.py` (MLflow per session), `corvus-pilot history`

---

## IMPL Phase 3b — Pilot V3 Autonomous
> V3: hypothesis generation, meta-analysis, safety module, autonomous cycle with DVC, shadow/canary deployment, agent evaluation harness.

- [ ] **`[IMPL-037]`** Hypothesis generator — `v3_autonomous/hypothesis_gen.py`, `v3_autonomous/memory/long_term_memory.py`: `Hypothesis` Pydantic model (must be falsifiable), LLM structured JSON output; read-only past data
- [ ] **`[IMPL-038]`** Meta-analyst — `v3_autonomous/meta_analyst.py`: `meta_analyze_algorithm_performance()`, inverse-variance weighted Cliff's delta, 95% CI; uses `corvus_corone.analysis.statistical.cliffs_delta`
- [ ] **`[IMPL-039]`** Safety module — `v3_autonomous/safety.py`: `@requires_confirmation(max_repetitions=50, max_budget=200)`, `validate_research_question()` (injection patterns), `LoopDetector`, `ReadOnlyRepository`
- [ ] **`[IMPL-040]`** ML foundations: evaluation — `v3_autonomous/ml_foundations/evaluation.py`: L1/L2 regularization, `kfold_cv()` from scratch, `evaluate_agent_calibration()`, `CalibratedPredictor` with isotonic regression
- [ ] **`[IMPL-041]`** Autonomous cycle — `v3_autonomous/cycle.py`, `dvc.yaml` (stages: fetch_studies → train_predictor → run_autonomous_cycle), `.github/workflows/autonomous.yml` (weekly cron + push trigger)
- [ ] **`[IMPL-042]`** Shadow/canary deployment — `v3_autonomous/deployment.py`: `ModelRouter`, deterministic A/B routing by `md5(thread_id)`, shadow mode (log but never serve), canary (5%→50%→100%)
- [ ] **`[IMPL-043]`** Agent evaluation harness — `v3_autonomous/evals.py`: `pass_at_k(n, c, k)` (Chen et al. 2021), 10 standard test cases; targets: pass@1 ≥ 0.6, safety_violations = 0; CI trigger on PRs to `v3_autonomous/`
- [ ] **`[IMPL-047]`** Portfolio — `README.md` (V1/V2/V3 narrative), `docs/architecture.md` (C1 Mermaid + design philosophy), `demo/demo.py` + `demo/demo_autonomous.py`; demo scripts run in CI <!-- check-docs: planned -->

---

## IMPL Phase 4 — Learner Actor
> Learner implementation: Algorithm Visualization Engine, Socratic Guide (LangGraph node), Algorithm Genealogy module.

- [ ] **`[IMPL-044]`** Algorithm Visualization Engine — `learner/visualization_engine.py`: convergence animation, parameter sensitivity heatmap, search trajectory, Pareto front, algorithm genealogy timeline · *Refs: REF-TASK-0027, UC-07*
- [ ] **`[IMPL-045]`** Socratic Guide — `v2_researcher/agents/socratic_guide.py`: LangGraph node activated by `state["interaction_mode"] == "socratic"`, generates bridging questions, never direct answers; CLI `--mode socratic` · *Fulfills: REF-TASK-0028, UC-09*
- [ ] **`[IMPL-046]`** Algorithm Genealogy — `learner/genealogy.py` + `learner/data/genealogy_data.json`: `AlgorithmNode`, `Genealogy` directed graph, lineage (MAB 1933 → BayesOpt 1998 → TPE 2011) and CMA-ES/NSGA-II history; tutorial `docs/06-tutorials/07-learner-algorithm-genealogy.md` · *Refs: REF-TASK-0030, UC-10*
- [ ] **`[IMPL-048]`** Contextual Algorithm Help — `learner/algorithm_help.py`: how, why and where explanations of established algorithm mechanics; open research questions are redirected to Socratic mode · *Refs: REF-TASK-0026, UC-08*

---

## Learner Actor — Education Platform
> New actor introduced after V1: Learner persona with Algorithm Visualization, Socratic guidance mode, algorithm history/evolution features. Requires C1, SRS, C2, GLOSSARY updates.

- [x] **[REF-TASK-0025] Add Learner actor to C1 context document** — role, goals, gives/gets, relationship to Researcher data flow, C1 diagram update ·
- [x] **[REF-TASK-0026] Add Learner use cases to SRS §3** — UC-07 (visualization), UC-08 (contextual help), UC-09 (Socratic), UC-10 (algorithm history), UC-11 (explore Researcher results). *Numbers corrected 2026-09-09: this line predated the renumbering that made UC-06 the Researcher's export case.* ·
- [x] **[REF-TASK-0027] Add Algorithm Visualization Engine container to C2** — matplotlib/plotly/manim; ADR for technology choice; diagram update ·
- [x] **[REF-TASK-0028] Add Socratic Guide component to C2/C3** — LangGraph `--mode socratic`; guides toward understanding rather than answering ·
- [x] **[REF-TASK-0029] Add Learner terms to GLOSSARY.md** — Learner, Algorithm Visualization, Algorithm Genealogy, Socratic Mode ·
- [x] **[REF-TASK-0030] Add Learner education tutorials** — visualization (`UC-07`), Socratic mode (`UC-09`), algorithm genealogy explorer (`UC-10`) ·
- [x] **[REF-TASK-0068] Define or rename three orphaned Learner-actor participant names.

---

## V2 Horizon — Platform & Distributed Execution
> Planned. Not in V1 scope. Enabled by server-ready data layer from ADR-001 — no data migration required.

| Feature | Dependency |
|---|---|
| V2 Platform Server — shared result repository, study discovery | `ServerRepository` implementing same `Repository` interface |
| Persistent identifiers (DOIs) for published studies | Platform Server |
| Cross-researcher comparison and aggregation | Platform Server |
| HPC/Cloud distributed `ExperimentRunner` | `Runner` interface abstraction (already designed) |
| Community governance tooling | Platform Server + governance decisions |

---

## Dependency Graph (critical path)

```
MANIFESTO ──► C1 ──► C2/C3 (C4 removed by ADR-028)
                           │
                           ├──► SRS §4/§8 (REF-TASK-0008, 0013) — unblocked after Phase 1
                           ├──► docs/03-technical-contracts/01-data-format/01-index.md update (REF-TASK-0022) — after IMPL-021
                           └──► 02-interface-contracts/01-index.md (REF-TASK-0023) — after IMPL-010

REF-TASK-0005/0006/0007 spikes ──► IMPL-024/025/023 bridges ──► SRS §7 (REF-TASK-0012)
REF-TASK-0024 spike ──► IMPL-022 bulk storage (ADR-010)

REF-TASK-0037 (public API contract) ──► IMPL-017 (Public API + CLI)

REF-TASK-0069 (scope) ──► 0070 (worked examples) ──► 0071 (problem types)
REF-TASK-0071 ──► 0072 (data, evaluation) ──► 0073 (algorithm interface)
REF-TASK-0071 ──► 0074 (metrics) ──► 0075 (statistics)
REF-TASK-0071..0075 ──► 0076 (study plan) ──► 0077 (execution record) ──► 0078 (seeded faults)
REF-TASK-0071/0072 ──► IMPL-001/002/003    REF-TASK-0073 ──► IMPL-004/005/007
IMPL-049 ──► 010/051 ──► 059    IMPL-010 ──► 005/002 ──► 017a ──► 050 ──► 007
IMPL-051 ──► 060 ──► 061        IMPL-007/060 ──► 052 ──► 053/054/055/011
IMPL-011 ──► 012 ──► 014 ──► 016 ──► 017/056/057 ──► 058 ──► 018 (release)

REF-TASK-0069/0074 ──► IMPL-013 ──► IMPL-015 (proposed for after V1)

REF-TASK-0071 ──► 0079 (glossary)          REF-TASK-0079/0080 ──► IMPL-018 (release)
REF-TASK-0074 ──► IMPL-011                 REF-TASK-0075 ──► IMPL-012
REF-TASK-0076 ──► IMPL-009/010/016/017     REF-TASK-0077 ──► IMPL-007/009/010/011/014

Phase 0 ──► Phase 1 (IMPL-001..017, 049..061) ──► Phase 2 (IMPL-018..027)
                                                    │
                                          ──► Phase 3a (IMPL-028..036) V2 Researcher
                                          ──► Phase 3b (IMPL-037..043, 047) V3 Autonomous
                                          ──► Phase 4  (IMPL-044..046, 048) Learner Actor

REF-TASK-0016 (ECDF) ──► IMPL-013/019    REF-TASK-0020 (test tree) ──► IMPL-012/020
REF-TASK-0021 (diversity) ──► IMPL-016/020

REF-TASK-0025 ──► 0026 ──► 0027 ──► 0028 ──► 0029 ──► 0030 (Learner doc)
                                                              │
                                               ──► IMPL-044 (Visualization Engine)
                                               ──► IMPL-045 (Socratic Guide)
                                               ──► IMPL-046 (Algorithm Genealogy)
```

---

## Milestone: V1 Consistency — third audit (2026-09-10, second session)
> Findings from an independent binding-measurement session, run against the audit brief that
> asked for one. Fixed in the same change: `docs/README.md`'s "two C2 documents" wording (ADR-026
> lists three, one of which is not C2); `cc.create_study()`'s self-contradiction on whether the
> returned Study is locked or draft (ADR-013 already settled this; the contract's own example
> three lines below the wrong text already showed `"draft"`); FR-09 and the acceptance test
> strategy naming `seed_strategy` instead of `root_seed` (ADR-017) as the field that drives
> deterministic seed assignment; and ADR-009's Enforcement section, superseded by ADR-013,
> ADR-015 and ADR-020 and never updated to match its own Decision section — recorded as
> [ADR-031](02-design/02-architecture/01-adr/adr-031-adr-009-enforcement-section-superseded.md). What
> could not be closed by editing is below.

- [x] **[REF-TASK-0064] Decide what `seed_strategy` means, if anything, after ADR-017.** *(Closed
  2026-09-10: option A — retracted.)* Investigated before deciding, per the request that opened
  this round of implementation: checked what operational content each of the three values could
  still have. None does. `"sequential"` already describes the only order ADR-017 permits (spawn
  in run-plan order: problem index, then algorithm index, then repetition index) — it names the
  default, not a choice. `"random"` is the exact non-reproducible mechanism ADR-017 rejected
  `random.randint`/`secrets.randbelow` for. `"latin-hypercube"` sought better statistical
  independence between seed streams than naive assignment — which `SeedSequence.spawn()` already
  guarantees unconditionally, by construction, per ADR-017's own rationale ("produces streams that
  are independent by construction"). The field predates ADR-017: it is one of the four competing
  seed mechanisms ADR-017's Context section lists, the one living in `04-public-api-contract.md`.
  ADR-017's Consequences section recorded that `04-study.md` "gains a `root_seed` field" but never
  recorded that `seed_strategy` should leave — an incomplete supersession, the same shape of gap
  ADR-031 later named and fixed for ADR-009's Enforcement section, just never caught here. Removed
  from `create_study()`, the `Study` view object (replaced by `root_seed: int | None`, `None`
  while draft — a nullability the storage schema had not stated either, also corrected), FR-28
  (`sampling_strategy` keeps its independent requirement, grounded in ADR-002), the CLI spec
  example, the report format's Study Configuration section (now shows Root Seed), the schema
  diagram, both tutorials, and two repository-code required-field lists that would otherwise have
  silently stopped enforcing anything once the parameter was gone from the contract they validate
  against. Searched the whole tree for the term after removing it, per the audit's own rule, to
  confirm no instance was missed. *Fulfills IMPL-008, IMPL-016.*

- [x] **[REF-TASK-0065] Performance Record Reader: closed 2026-09-10 (option A, all four).**
  `save_bulk_performance_records(run_id) -> None` formalized on `RunRepository` with
  preconditions, postconditions and a `StorageError` exception. `get_performance_records()` gains
  `EntityNotFoundError` for an unknown `run_id`, matching every sibling `get_*` method; an
  existing Run with zero records returns `[]`, not an error. The `ArrowIOError` fallback gained a
  sixth mandatory structured-logging event, `Format fallback` (`WARNING`), in
  `07-cross-cutting-contracts.md`. Parquet/`.jsonl` divergence after a partial write is resolved
  by the same rule that already made `.jsonl` the source of truth: on a count mismatch,
  `.jsonl` wins and `.parquet` is regenerated — self-healing, not a caller-visible error, via the
  same path as a schema-version mismatch.
  Two of the original six had already closed via REF-TASK-0057 (schema-version comparison no
  longer presupposes an undecided field; the `.jsonl` example now shows all required fields).
  *Fulfills IMPL-009, IMPL-022.*

- [x] **[REF-TASK-0066] Response Mapper: closed 2026-09-10 (option A, all five).**
  `MetricStatistics`' five fields are now `float | None` — the Response Mapper fills only what
  the metric's open `AggregateValue.statistics` map actually contains, documented explicitly as
  "every field may be `None`, a caller must check" rather than widening the object into an open
  map itself (which would have cost the refactor-safety DQ-3 chose named attributes for).
  `n_runs`'s two conflicting formulas in `08-result-aggregate.md` are resolved: `n_runs` is the
  aggregate-level count of non-`failed` Runs (`completed` + `budget_exhausted`); `n_successful` is
  a **per-metric** count that may be less than `n_runs`, not added back into it — the old rule
  conflated the two. `noise_level`'s `"<type>_<param>"` grammar is now derivable: added
  `objective.noise_characterization` to the Problem Instance schema (`"<type> σ=<param>"`) — there
  was no field to parse before, since "include characterization in notes" referred to a `notes`
  field that never existed. `Study`/`Run` gained the DQ-3-style rename notes `ResultAggregate`
  already had. `budget_exhausted` is now a documented third value of the view's `Run.status`,
  grouped with `"completed"` as non-failed for aggregation purposes. *Fulfills IMPL-017.*

- [x] **[REF-TASK-0067] Instance Validator (Problem Repository): closed 2026-09-10 (option B,
  plus one A per clarification).**
  >
  > **`InterfaceViolationError` asymmetry — resolved by ADR-033.** It is not a gap: a Problem
  > Instance is a data record, not code satisfying an interface, so it cannot fail an
  > interface-conformance check in the sense the Algorithm side means. `register_problem()` was
  > already correct — `ValidationError` for every rejection — the taxonomy's "or Problem" wording
  > in ADR-015 was not. Narrowed by ADR-033, following the ADR-025 supersession convention; ADR-015's
  > Status line updated.
  >
  > **`ContinuousVariable`/`IntegerVariable`/`CategoricalVariable` formalized.** `02-problem-instance.md`
  > previously described `variables` as a generic `object` with `bounds` or `choices`, while FR-02's
  > own acceptance criterion already named `ContinuousVariable` with `lower`/`upper` — a schema
  > citing a type no document defined. Added the three shapes with `lower`/`upper` (matching FR-02's
  > vocabulary, and IMPL-003's already-planned class names) and `choices`; propagated `lower`/`upper`
  > through every place that had used the old `bounds` tuple — `get_parameter_schema()`
  > (REF-TASK-0058), `register_problem()`'s example and exception table, the algorithm-author
  > tutorial, and `nevergrad_adapter.py` itself.
  >
  > **"required provenance" — resolved A per clarification.** Made explicit: `provenance` itself is
  > unconditionally required; `source_reference` is conditionally required (when `provenance` is
  > `adapted_from_*` or `real_ml_task`) — the only actually-conditional rule in the schema. Updated
  > the Instance Validator's responsibility description in `12-problem-repository/01-index.md`.
  >
  > **Message format — list-based, per UC-04 F1.** UC-04's F1 already specified "rejection message
  > lists the missing fields" — a normative source this task did not need to invent, only connect
  > to a concrete format. `register_problem()`/`register_algorithm()` now document a
  > multi-issue message format distinct from `create_study()`'s single-first-violation convention,
  > which fits fewer, more interdependent parameters.
  *Fulfills IMPL-002.*

---

## Milestone: V1 Generalization — Specification
> V1 covers algorithms in general, with two problem types: HPO and classification. These tasks
> change the specification first; the implementation tasks they block follow the changed
> contracts. The full text of each task, with the decisions it has to make, is in its GitHub issue.

- [ ] **[REF-TASK-0069] Redefine the V1 scope: algorithms in general, with HPO as one problem type**
  - *Problem:* the MANIFESTO and the SRS describe a system for hyperparameter optimization only, while V1 is to cover comparative studies of algorithms in general, with two problem types: HPO and classification.
  - *Outcome:* an approved MANIFESTO change, an updated V1 Release Scope and a new ADR.
  - *Done when:* every conflict listed in the issue has a decision or a named task that will make it, and the maintainer has approved the MANIFESTO change.
  - *Depends on:* nothing
- [ ] **[REF-TASK-0070] Work through one HPO study and one classification study on paper**
  - *Problem:* the shared design for two problem types has not been tested on a complete study.
  - *Outcome:* two complete worked examples and a table of common, type-specific and removable fields.
  - *Done when:* both examples pass through every step without invented fields, and every place that does not fit has a named task.
  - *Depends on:* REF-TASK-0069
- [ ] **[REF-TASK-0071] Define problem types in the requirements and the Problem Instance contract**
  - *Problem:* `02-problem-instance.md` has no problem type and requires hyperparameter fields of every problem; FR-33 and CV-021 require a spread that has no meaning for classification.
  - *Outcome:* requirements and a contract with two problem types, and an explanation of how to add another.
  - *Done when:* both examples from REF-TASK-0070 can be written in the new contract, and a problem missing a field its type requires does not conform to it.
  - *Depends on:* REF-TASK-0070
- [ ] **[REF-TASK-0072] Bind data and evaluation code to the Problem Instance**
  - *Problem:* no contract field identifies the data, its checksum, the train/test split or the version of the evaluation code.
  - *Outcome:* the data and evaluation part of the problem contract, and the rule for passing data to an algorithm.
  - *Done when:* the problem record shows which code and which data will be used, and the contract says explicitly what the algorithm does not receive.
  - *Depends on:* REF-TASK-0071
- [ ] **[REF-TASK-0073] Extend the Algorithm Interface to both problem types**
  - *Problem:* `initialize` cannot receive task data, an algorithm cannot declare the problem types it supports, and no contract says how a registry entry becomes a running algorithm.
  - *Outcome:* an extended interface contract and two minimal algorithms, one multi-step and one single-step.
  - *Done when:* both algorithms pass a shared conformance test, an algorithm with a missing method fails it, and the path from registry entry to execution is described without gaps.
  - *Depends on:* REF-TASK-0071, REF-TASK-0072
- [ ] **[REF-TASK-0074] Define the mandatory metrics for each problem type**
  - *Problem:* the Standard Reporting Set is one fixed list with no classification metrics, and `RELIABILITY-SUCCESS_RATE` needs a target the Study does not contain.
  - *Outcome:* a list of mandatory metrics per type and a hand-calculated example.
  - *Done when:* every metric has a definition, a direction and a rule for failed runs, and the example has expected numbers for both types.
  - *Depends on:* REF-TASK-0071
- [ ] **[REF-TASK-0075] Decide the test, correction and effect size, and what happens with too few problems**
  - *Problem:* the test for more than two algorithms ignores the paired design that the methodology itself declares, and with the ADR-009 floor of five problems a two-sided exact Wilcoxon test cannot reach 0.05.
  - *Outcome:* a corrected methodology and a hand-calculated example.
  - *Done when:* for two and for more than two algorithms it is clear which test, correction and effect size apply, the example has expected numbers, and the case of too few problems has a described path.
  - *Depends on:* REF-TASK-0071, REF-TASK-0074
- [ ] **[REF-TASK-0076] Complete the Study contract so that a program can check the whole plan**
  - *Problem:* the Study has no significance threshold, correction method, time limit or required environment, and the budget and `study_type` differ between the record and the API.
  - *Outcome:* a complete plan contract with one valid and several invalid example files.
  - *Done when:* every field has a type and a validation rule, each invalid file names the rule it breaks, and step-recording fields are required only for multi-step types.
  - *Depends on:* REF-TASK-0071, REF-TASK-0072, REF-TASK-0073, REF-TASK-0074, REF-TASK-0075
- [ ] **[REF-TASK-0077] Define the execution record and what counts as a deviation from the plan**
  - *Problem:* CV-015 and `cc.generate_reports()` each wait for the other, dependency versions have no field, `n_runs` has two meanings, and no contract defines a deviation or a trial run.
  - *Outcome:* a record contract and a table of what is recorded, when it is checked and what happens on a mismatch.
  - *Done when:* every item of the plan has a check in the table or the note "cannot be checked", and a study can reach the completed state without a deadlock.
  - *Depends on:* REF-TASK-0076
- [ ] **[REF-TASK-0078] Write the seeded-fault catalogue before the checks exist**
  - *Problem:* nothing states in advance which faults the conformance checks must detect.
  - *Outcome:* a catalogue of faulty and correct cases, with the expected reaction and stage of detection.
  - *Done when:* every check has at least one faulty and one correct case, and the expectations are in the repository history before the code of the checks.
  - *Depends on:* REF-TASK-0076, REF-TASK-0077
- [ ] **[REF-TASK-0079] Generalize the glossary and requirements beyond HPO**
  - *Problem:* the glossary and the requirements describe the whole system in terms of HPO, which contradicts the wider scope.
  - *Outcome:* a corrected glossary and requirements, and a list of the places where HPO stays on purpose.
  - *Done when:* every occurrence of "HPO" in the glossary and the requirements is corrected or is on that list.
  - *Depends on:* REF-TASK-0071
- [ ] **[REF-TASK-0080] Address the external methodology review**
  - *Problem:* comments from an external review of the plan and the analysis rules need a place where each one is decided before the release.
  - *Outcome:* a list of comments with their status, and corrected rules or code.
  - *Done when:* every comment received before the release is implemented, rejected with a reason or listed in the known limitations, and the end-to-end tests and the seeded-fault evaluation pass again. If there is no review, the task ends with a record of its absence.
  - *Depends on:* IMPL-012, the end-to-end tests and the seeded-fault evaluation; optionally the review itself

---

## Open Tasks Index

### Documentation Tasks (REF-TASK)

All documentation REF-TASKs are tracked by the milestone sections above (✅ = complete, [ ] = pending).
The authoritative status for each task is the checkbox in the relevant milestone section — not this index.

Documentation tasks:
- [ ] **REF-TASK-0014** — Metric taxonomy extensions *(Post-V1, deferred — requires real study data)*
- [ ] **REF-TASK-0018** — Research question archetypes *(Post-V1, deferred — requires real study data)*
- [x] **REF-TASK-0040** — Requirements for the Python facade and the CLI. The Public API + CLI
  container was in V1 scope with no functional requirement behind it: the C3 components cited
  FR-28 and FR-29, which had been renumbered to Study Design Guidance. Closed by FR §4.10
  (FR-39..FR-42), which promotes the decisions already recorded in `04-public-api-contract.md`,
  `02-cli-spec.md` and ADR-015/ADR-016 to the layer that decides what V1 contains.
  *(Found by the C3 semantics pass, 2026-09-09; closed the same day.)*
- [x] **REF-TASK-0041** — Run and Experiment failure model, closed by ADR-027
- [x] **REF-TASK-0042** — semantics for four signature-only Repository methods
- [x] **REF-TASK-0043** — `02-statistical-methodology.md` §4, §5, §6
- [x] **REF-TASK-0044** — parametric branch of the test selection tree, and the §3.7 default α
- [x] **REF-TASK-0045** — ADR-010 Parquet columns against ADR-023, closed by ADR-025
- [x] **REF-TASK-0046** — record the ADR-016/018/019 exception to ADR-012 normativity, closed by ADR-026
- [x] **REF-TASK-0047** — Corvus Pilot V3 against AP-4 and AP-7, closed by ADR-030
- [x] **REF-TASK-0048** — deprecation policy written; the rest deferred explicitly and no longer cited as policy
- [x] **REF-TASK-0049** — acceptance tests for FR-27..FR-31 and FR-39..FR-42
- [x] **REF-TASK-0050** — decide the future of the C3 and C4 layers, closed by ADR-028
- [x] **REF-TASK-0051** — `study_type` and `test_type: "none"`, reconciled by ADR-029 and `CV-024`
- [x] **REF-TASK-0052** — `cc.register_problem()`/`cc.register_algorithm()` added to the facade
- [x] **REF-TASK-0053** — Ecosystem Bridge interface contract (§7) written; `cc.preview_export()`/`cc.export()` added
- [x] **REF-TASK-0054** — `cc.verify_experiment()` added, backing `corvus verify`
- [x] **REF-TASK-0055** — `p_value_adjusted`; `HypothesisTestSummary` split from `StatisticalTestResult`
- [x] **REF-TASK-0056** — Report gains a `scope` field; Scope Statement HTML renders from it
- [x] **REF-TASK-0057** — `schema_version` added to the Performance Record; schema version 0.0.3 → 0.0.4
- [x] **REF-TASK-0058** — all 4 closed: `get_parameter_schema()`, `code_reference` via ADR-032, `contribution_type`, `implementation` param
- [x] **REF-TASK-0059** — Limitations Enforcer is the authoritative post-render check; closed pattern list replaces "or any equivalent"
- [x] **REF-TASK-0060** — ADR-009 enforcement clauses reversed by ADR-013, ADR-015 and ADR-020, closed by ADR-031
- [x] **REF-TASK-0061** — exceptions of the Algorithm Interface; Nevergrad requirement brought into the ADR-015 taxonomy via new `PreconditionViolationError`
- [x] **REF-TASK-0062** — `StorageError` added to the facade exception list and CLI exit code `6`
- [x] **REF-TASK-0063** — binding re-measurement complete, and all remaining unread layers read (2026-09-10, third session)
- [x] **REF-TASK-0068** — UC-08/UC-11 renamed to Corvus Pilot components; UC-10 renamed to Algorithm Visualization Engine (rendering only — genealogy data store still undesigned)
- [x] **REF-TASK-0064** — `seed_strategy` retracted; `root_seed` (nullable pre-lock) is what governs
- [x] **REF-TASK-0065** — Performance Record Reader: `save_bulk_performance_records()` formalized, `EntityNotFoundError`, format-fallback log event, divergence rule
- [x] **REF-TASK-0066** — Response Mapper: `MetricStatistics` nullable + documented, `n_runs`/`n_successful` reconciled, `noise_characterization` field added, rename notes, `budget_exhausted` mapped
- [x] **REF-TASK-0067** — Instance Validator: `InterfaceViolationError` scoped to Algorithm (ADR-033), variable types formalized, provenance clarified, list-based message format
- [ ] **REF-TASK-0069** — scope of V1: algorithms in general, HPO as one problem type
- [ ] **REF-TASK-0070** — one HPO study and one classification study worked through on paper
- [ ] **REF-TASK-0071** — problem types in the requirements and the Problem Instance contract
- [ ] **REF-TASK-0072** — data, split and evaluation code bound to the Problem Instance
- [ ] **REF-TASK-0073** — Algorithm Interface extended to both problem types
- [ ] **REF-TASK-0074** — mandatory metrics for each problem type
- [ ] **REF-TASK-0075** — test, correction, effect size, and the case of too few problems
- [ ] **REF-TASK-0076** — Study contract a program can check in full
- [ ] **REF-TASK-0077** — execution record and deviations from the plan
- [ ] **REF-TASK-0078** — seeded-fault catalogue, written before the checks
- [ ] **REF-TASK-0079** — glossary and requirements generalized beyond HPO
- [ ] **REF-TASK-0080** — external methodology review addressed

### Implementation Tasks (IMPL)

| Task | Phase | Key Output |
|---|---|---|
| IMPL-000 — Monorepo setup | Phase 0 | uv workspace, pyproject.toml, CI skeleton |
| IMPL-001 — Problem Interface | Phase 1 | `problems/base.py`; part of IMPL-002 |
| IMPL-002 — Two problem types | Phase 1 | `problems/registry.py`, example problems of both types |
| IMPL-003 — Search space types | Phase 1 | `problems/search_space.py`; part of IMPL-002 |
| IMPL-004 — Algorithm Interface | Phase 1 | `algorithms/base.py`; part of IMPL-005 |
| IMPL-005 — Algorithm registration and loading | Phase 1 | `algorithms/registry.py`, `random_search.py` |
| IMPL-006 — Optuna TPE adapter | Phase 1 | `adapters/optuna_adapter.py`, tutorial |
| IMPL-007 — Sequential Experiment Runner | Phase 1 | `runner/runner.py` |
| IMPL-008 — Seed Manager | Phase 1 | `runner/seed_manager.py`; part of IMPL-007 |
| IMPL-009 — Data entities | Phase 1 | `entities.py`; part of IMPL-010 |
| IMPL-010 — Data records and local storage | Phase 1 | `entities.py`, `repository/`, contract tests |
| IMPL-011 — Metrics and result summaries | Phase 1 | `analysis/metrics.py`, 03-metric-taxonomy/01-index.md refs |
| IMPL-012 — Significance testing and effect sizes | Phase 1 | `analysis/statistical.py` |
| IMPL-013 — Anytime performance | Phase 1 | `analysis/anytime.py`, progress curves, ECDF; proposed for after V1 |
| IMPL-014 — Basic study report | Phase 1 | `reporting/reports.py`, HTML template |
| IMPL-015 — Report visualizations | Phase 1 | `reporting/visualizations.py`, VIZ-L1-01..04; proposed for after V1 |
| IMPL-016 — Integration behind the Python API | Phase 1 | `api.py`, `orchestrator.py` |
| IMPL-017 — Command-line interface | Phase 1 | `cli.py`, the six commands of `02-cli-spec.md` |
| IMPL-017a — Plan creation, validation and locking | Phase 2 | `orchestrator.py` |
| IMPL-049 — Review process for AI-written code | Phase 1 | contribution guide, pull request template |
| IMPL-050 — Conformance check before execution | Phase 1 | `conformance.py` |
| IMPL-051 — Process isolation | Phase 1 | `runner/isolation.py` |
| IMPL-052 — Budget enforcement and failed runs | Phase 1 | budget and failure tests |
| IMPL-053 — Short trial run | Phase 1 | `runner/trial.py` |
| IMPL-054 — Conformance check after execution | Phase 1 | list of deviations |
| IMPL-055 — Raw data export | Phase 1 | `export/raw_data.py` |
| IMPL-056 — End-to-end and reproducibility tests | Phase 1 | tests in CI |
| IMPL-057 — Seeded-fault evaluation | Phase 1 | results table |
| IMPL-058 — User documentation and worked example | Phase 1 | tutorials, example |
| IMPL-059 — Minimal path from plan to result | Phase 1 | example script, CI test |
| IMPL-060 — Time limit | Phase 1 | `runner/time_limit.py` |
| IMPL-061 — Stopping child processes | Phase 1 | `runner/process_tree.py` |
| IMPL-018 — Publish the V1 release | Phase 2 | tagged version, installation with `pip` |
| IMPL-019 — ADR-007 + ADR-008 ECDF + SRS | Phase 2 | ADR-007/008, 03-metric-taxonomy/01-index.md §3 |
| IMPL-020 — ADR-009 + statistical-methodology | Phase 2 | ADR-009, 02-statistical-methodology.md §2/§3 |
| IMPL-021 — Sensitivity documentation | Phase 2 | SensitivityReport schema, docs/03-technical-contracts/01-data-format/03-algorithm-instance.md |
| IMPL-022 — Bulk PerformanceRecord storage | Phase 2 | ADR-010, `save_bulk_records()` |
| IMPL-023 — IOHprofiler bridge | Phase 2 | `bridge/iohprofiler.py`, .dat + .meta.json |
| IMPL-024 — COCO bridge | Phase 2 | `bridge/coco_exporter.py` (spike first) |
| IMPL-025 — Nevergrad adapter | Phase 2 | `adapters/nevergrad_adapter.py` (spike first) |
| IMPL-026 — LLM-as-judge | Phase 2 | `analysis/llm_judge.py`, ManifestoReview |
| IMPL-027 — RAG over papers/ | Phase 2 | `papers_rag.py`, FAISS + Ollama |
| IMPL-028 — Pilot setup | Phase 3a | corvus_corone_pilot workspace entry |
| IMPL-029 — MCP Server | Phase 3a | `v2_researcher/mcp_server.py` |
| IMPL-030 — ReAct agent demo | Phase 3a | `agents/react_demo.py`, manual loop |
| IMPL-031 — LangGraph graph | Phase 3a | `v2_researcher/graph.py`, interrupt + checkpoint |
| IMPL-032 — ML foundations: autograd | Phase 3a | `ml_foundations/autograd.py`, Value class |
| IMPL-033 — ML foundations: surrogate | Phase 3a | `ml_foundations/surrogate.py`, GP + UCB |
| IMPL-034 — Multi-agent system | Phase 3a | Planner, Executor, Analyst + supervisor |
| IMPL-035 — ML foundations: predictor | Phase 3a | `ml_foundations/predictor.py`, SHAP |
| IMPL-036 — V2 finalization | Phase 3a | CLI, MLflow tracking, thread memory |
| IMPL-037 — Hypothesis generator | Phase 3b | `v3_autonomous/hypothesis_gen.py` |
| IMPL-038 — Meta-analyst | Phase 3b | `v3_autonomous/meta_analyst.py`, pooled Cliff's δ |
| IMPL-039 — Safety module | Phase 3b | `v3_autonomous/safety.py`, guards + ReadOnlyRepo |
| IMPL-040 — ML foundations: evaluation | Phase 3b | k-fold CV, calibration, L1/L2 from scratch |
| IMPL-041 — Autonomous cycle | Phase 3b | `cycle.py`, `dvc.yaml`, weekly cron workflow |
| IMPL-042 — Shadow/canary deployment | Phase 3b | `deployment.py`, ModelRouter, A/B by md5 |
| IMPL-043 — Agent evaluation harness | Phase 3b | `evals.py`, pass@k, 10 test cases |
| IMPL-044 — Algorithm Visualization Engine | Phase 4 | `learner/visualization_engine.py` |
| IMPL-045 — Socratic Guide | Phase 4 | `agents/socratic_guide.py`, --mode socratic |
| IMPL-046 — Algorithm Genealogy | Phase 4 | `learner/genealogy.py`, genealogy_data.json |
| IMPL-047 — Portfolio | Phase 3b | README, docs/architecture.md, demo scripts | <!-- check-docs: planned -->
| IMPL-048 — Contextual Algorithm Help | Phase 4 | `learner/algorithm_help.py` |
