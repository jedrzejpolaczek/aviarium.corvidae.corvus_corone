# §5 Repository Interface

> Index: [01-index.md](01-index.md)

The Repository layer provides read/write access to all persistent entities. Storage layout
and format are implementation details — callers interact only through these interfaces.

→ Used by: all containers that need to access stored artifacts

**Design decisions recorded here:**
- **Domain-specific repositories.** Each entity type has its own repository interface.
  This avoids a bloated monolithic interface and allows independent versioning and testing
  of each domain. A `RepositoryFactory` groups all domain repositories and is the single
  object passed to components that need cross-entity access.
- **Entity immutability (all repositories, ADR-020).** Registered entities are never modified.
  A revision is a **new entity with a new UUID**; the old entity records `deprecated`,
  `deprecation_reason` and `superseded_by`. `get_*(id)` therefore returns the same content for
  the lifetime of the store, which is what makes a Run's inputs reproducible. There is no
  version-addressed retrieval and no `version` parameter. The `version` field on an entity is
  human-readable metadata for display and citation, never an addressing key —
  required for reproducibility (MANIFESTO Principle 19).
  → versioning policy: [02-versioning-governance.md §1](../../05-community/02-versioning-governance.md)
- **Server-compatible IDs.** All entity IDs are UUIDs. No file paths in method signatures.
  → ADR-001

---

### RepositoryFactory

Groups all domain repositories. Components that need cross-entity access receive a
`RepositoryFactory` instance rather than individual repositories.

```
RepositoryFactory {
    problems:    ProblemRepository
    algorithms:  AlgorithmRepository
    studies:     StudyRepository
    experiments: ExperimentRepository
    runs:        RunRepository
    aggregates:  ResultAggregateRepository
    reports:     ReportRepository
}
```

`LocalFileRepository` (V1) implements all seven domain interfaces and exposes itself as a
`RepositoryFactory`. Server-backed implementations (V2) replace individual interfaces
independently without changing the factory contract.

---

### ProblemRepository

#### get_problem(id: str) → ProblemInstance
Returns the Problem Instance with the given ID. Content is immutable, so the same ID always
returns the same record, including for deprecated entities (ADR-020).

**Exceptions:** `EntityNotFoundError`


> **Ordering.** No `list_*` method guarantees an order. A caller that needs a stable one
> sorts by `id`, which every entity has and which never changes. Specifying an order here
> would bind every backend to it, and the V2 `ServerRepository` (ADR-001) will not be
> returning rows in local-file directory order.

#### list_problems(filters: ProblemFilter | None = None) → list[ProblemInstanceSummary]
Returns summaries of all non-deprecated Problem Instances matching the filter.
`ProblemFilter` fields: `provenance`, `real_or_synthetic`, `min_dimensions`, `max_dimensions`,
`landscape_characteristics` (subset match). `None` returns all.

#### register_problem(problem: ProblemInstance) → str
Validates and persists a new Problem Instance. Returns the assigned ID.

**Preconditions:** all docs/03-technical-contracts/01-data-format/02-problem-instance.md validation rules pass
**Exceptions:** `ValidationError` — never `InterfaceViolationError`: a Problem Instance is a data
record, not code satisfying an interface, so it has no interface-conformance check to fail
(ADR-033, deliberate, not an omission)

#### deprecate_problem(id: str, reason: str, superseded_by: str | None = None) → None
Marks the Problem Instance as deprecated. Deprecation is the **only** permitted mutation of an
otherwise immutable entity (ADR-020): it changes how the entity is listed, never what it
contains, so a Run that referenced it still resolves to the same bytes.

Sets `deprecated` to `true`, `deprecation_reason` to `reason`, and, when given,
`superseded_by` to the identifier of the replacement.

**Preconditions:**
- the entity exists
- `reason` is a non-empty string. A deprecation without a stated reason cannot be
  reviewed, and the deprecation policy that governs the review is
  `05-community/02-versioning-governance.md` §3
- when `superseded_by` is given, it resolves to an existing entity of the **same kind**,
  is not the entity being deprecated, and does not already reach that entity by following
  `superseded_by` links. Supersession is a lineage, not a graph: a cycle would make
  "what replaced this?" unanswerable

**Postconditions:**
- the entity no longer appears in `list_*` results
- `get_*(id)` still returns it, byte-identical apart from the three supersession fields
- deprecating an already-deprecated entity succeeds and overwrites `deprecation_reason`
  and `superseded_by`. It is a correction, not an error: the alternative would make a
  mistyped reason permanent on an entity that cannot be replaced

**Exceptions:**
- `EntityNotFoundError` — no entity with this ID, or `superseded_by` names one that does
  not exist
- `ValidationError` — `reason` is empty, `superseded_by` is the entity itself, of the
  wrong kind, or would close a supersession cycle

**Referenced by a locked Study?** Deprecation still succeeds. `CV-018` rejects a Study
whose references are deprecated *at lock time*; afterwards the Study is a historical
record and its entities must stay resolvable, which is the whole reason deprecation
replaced deletion.

---

### AlgorithmRepository

#### get_algorithm(id: str) → AlgorithmInstance
**Exceptions:** `EntityNotFoundError`

#### list_algorithms(filters: AlgorithmFilter | None = None) → list[AlgorithmInstanceSummary]
`AlgorithmFilter` fields: `algorithm_family`, `supported_variable_types` (subset match),
`framework`, `contributed_by`.

#### register_algorithm(algorithm: AlgorithmInstance, implementation: type | None = None) → str
Validates and persists a new Algorithm Instance. Returns the assigned ID. `implementation`,
added 2026-09-10 (REF-TASK-0058), is the Algorithm class itself, passed directly by the caller
rather than fetched from `code_reference` — see `04-public-api-contract.md`
`cc.register_algorithm()` for why.

**Preconditions:** all docs/03-technical-contracts/01-data-format/03-algorithm-instance.md validation rules pass; `code_reference` is
version-pinned by form, and, when a live resolution attempt is possible, confirmed to resolve
(best-effort — ADR-032; UC-02 F2); `configuration_justification` is non-empty (UC-02 F3);
`hyperparameters` keys and values conform to `Algorithm.get_parameter_schema()` (ADR-015 extension,
REF-TASK-0058); `sensitivity_report` is present if `contribution_type == "community"`
(REF-TASK-0058)
**Exceptions:** `ValidationError`, `CodeReferenceError`, `InterfaceViolationError` — `implementation`
was given and does not define all six Algorithm Interface methods as callables (ADR-015; UC-02 F1).
Never raised when `implementation` is `None`, in which case no interface check runs at all
(REF-TASK-0058)

#### deprecate_algorithm(id: str, reason: str, superseded_by: str | None = None) → None
Marks the Algorithm Instance as deprecated. Deprecation is the **only** permitted mutation of an
otherwise immutable entity (ADR-020): it changes how the entity is listed, never what it
contains, so a Run that referenced it still resolves to the same bytes.

Sets `deprecated` to `true`, `deprecation_reason` to `reason`, and, when given,
`superseded_by` to the identifier of the replacement.

**Preconditions:**
- the entity exists
- `reason` is a non-empty string. A deprecation without a stated reason cannot be
  reviewed, and the deprecation policy that governs the review is
  `05-community/02-versioning-governance.md` §3
- when `superseded_by` is given, it resolves to an existing entity of the **same kind**,
  is not the entity being deprecated, and does not already reach that entity by following
  `superseded_by` links. Supersession is a lineage, not a graph: a cycle would make
  "what replaced this?" unanswerable

**Postconditions:**
- the entity no longer appears in `list_*` results
- `get_*(id)` still returns it, byte-identical apart from the three supersession fields
- deprecating an already-deprecated entity succeeds and overwrites `deprecation_reason`
  and `superseded_by`. It is a correction, not an error: the alternative would make a
  mistyped reason permanent on an entity that cannot be replaced

**Exceptions:**
- `EntityNotFoundError` — no entity with this ID, or `superseded_by` names one that does
  not exist
- `ValidationError` — `reason` is empty, `superseded_by` is the entity itself, of the
  wrong kind, or would close a supersession cycle

**Referenced by a locked Study?** Deprecation still succeeds. `CV-018` rejects a Study
whose references are deprecated *at lock time*; afterwards the Study is a historical
record and its entities must stay resolvable, which is the whole reason deprecation
replaced deletion.

---

### StudyRepository

#### get_study(id: str) → Study
**Exceptions:** `EntityNotFoundError`

#### list_studies(filters: StudyFilter | None = None) → list[StudySummary]
`StudyFilter` fields: `status` (`"draft"`, `"locked"`), `created_by`, `problem_ids` (overlap).

#### create_study(study: Study) → str
Persists a new Study in `"draft"` status. Returns the assigned ID.

**Preconditions:** all docs/03-technical-contracts/01-data-format/04-study.md validation rules pass

#### lock_study(id: str) → None
Transitions Study from `"draft"` to `"locked"`. After locking, `sampling_strategy`,
`log_scale_schedule`, `improvement_epsilon`, and `experimental_design` fields are immutable.

**Preconditions:** Study is in `"draft"` status; all required fields are present
**Exceptions:** `StudyAlreadyLockedError`, `ValidationError`

---

### ExperimentRepository

#### get_experiment(id: str) → Experiment
**Exceptions:** `EntityNotFoundError`

#### list_experiments(study_id: str | None = None) → list[ExperimentSummary]
Returns summaries of Experiments. With `study_id`, only those whose `study_id` matches;
without it, all of them. Experiments are never deprecated, so nothing is filtered out.

**Postconditions:** a `study_id` that matches no Experiment returns `[]`. It is not an
error: a Study that has been locked but not yet run legitimately has no Experiments, and a
caller cannot distinguish that from a typo by catching an exception anyway.

**Exceptions:** none.

#### create_experiment(experiment: Experiment) → str
Persists a new Experiment in `"running"` status. Returns the assigned ID.

**Preconditions:** referenced Study exists and is locked

#### update_experiment(id: str, **fields) → None
Updates mutable fields: `status`, `completed_at`. Immutable fields (`study_id`,
`execution_environment`) cannot be changed after creation.

**Exceptions:** `ImmutableFieldError`

---

### RunRepository

#### get_run(id: str) → Run
**Exceptions:** `EntityNotFoundError`

#### list_runs(experiment_id: str, filters: RunFilter | None = None) → list[RunSummary]
`RunFilter` fields: `status`, `problem_instance_id`, `algorithm_instance_id`.

#### create_run(run: Run) → str
Persists a new Run record. Returns the assigned ID.

#### update_run(id: str, **fields) → None
Updates mutable fields: `status`, `budget_used`, `completed_at`, `failure_reason`,
`cap_reached_at_evaluation`.

#### save_performance_records(run_id: str, records: list[PerformanceRecord]) → None
Appends Performance Records for the given Run to the primary `.jsonl` file (ADR-001, ADR-002).
Records must be in ascending `evaluation_number` order.

**Preconditions:** Run exists; `evaluation_number` sequence is strictly monotonic
**Exceptions:** `ValidationError`, `DuplicateEvaluationError`

#### save_bulk_performance_records(run_id: str) → None

> **Formalized 2026-09-10, REF-TASK-0065.** Previously named only in prose
> (`10-file-formats.md`), with no signature, precondition or exception list on this interface,
> although the Reader's read-preference logic (Parquet over `.jsonl`) depends on it existing.

Writes (or regenerates) the secondary `.parquet` file for the given Run from its `.jsonl` file,
once the Run's PerformanceRecord count reaches `bulk_storage_threshold` (ADR-010). The `.jsonl`
file is untouched — this method only ever reads it and writes `.parquet`, never the reverse.

**Preconditions:** Run exists; the Run's `.jsonl` file contains at least `bulk_storage_threshold`
records

**Postconditions:** the `.parquet` file's schema version matches the current §2.6 schema version;
every record in `.parquet` is identical to the same record in `.jsonl` (round-trip invariant,
`10-file-formats.md` §3.3)

**Exceptions:** `StorageError` — the `.jsonl` file cannot be read, or the `.parquet` file cannot
be written (e.g. disk full)

#### get_performance_records(run_id: str) → list[PerformanceRecord]
Returns all Performance Records for the given Run, sorted ascending by `evaluation_number`. Reads
`.parquet` in preference to `.jsonl` when both are present (`10-file-formats.md` §3.3).

**Exceptions:** `EntityNotFoundError` — no Run with `run_id` exists (added 2026-09-10,
REF-TASK-0065, for consistency with every other `get_*` method on this interface). A Run that
exists but has zero recorded PerformanceRecords yet is not an error — it returns `[]`.

---

### ResultAggregateRepository

#### get_result_aggregate(id: str) → ResultAggregate
**Exceptions:** `EntityNotFoundError`

#### list_result_aggregates(experiment_id: str) → list[ResultAggregate]
Returns every Result Aggregate belonging to the Experiment — one per
(Problem Instance, Algorithm Instance) cell that produced completed Runs.

**Postconditions:** an Experiment with no analysis run yet returns `[]`, and so does an
unknown `experiment_id`. Callers that need to tell the two apart call `get_experiment()`
first.

**Exceptions:** none.

#### save_result_aggregates(aggregates: list[ResultAggregate]) → None
Persists a batch of Result Aggregates. All aggregates must reference the same Experiment.

**Preconditions:** all docs/03-technical-contracts/01-data-format/08-result-aggregate.md validation rules pass; metric names in `metrics`
are valid entries in 03-metric-taxonomy/01-index.md

---

### ReportRepository

#### get_report(id: str) → Report
**Exceptions:** `EntityNotFoundError`

#### list_reports(experiment_id: str) → list[Report]
Returns every Report belonging to the Experiment. A completed Experiment has exactly two,
one `researcher` and one `practitioner` (ADR-019, `CV-015`); before reporting it has none.

**Postconditions:** an unknown `experiment_id` returns `[]`, as for the other `list_*`
methods.

**Exceptions:** none.

#### save_report(report: Report) → str
Persists a Report and its artifact. Returns the assigned ID.

**Preconditions:** `limitations` is non-empty (FR-21); `artifact_reference` is resolvable
**Exceptions:** `ValidationError`
