# Public API Facade Contract — corvus_corone

<!--
STORY ROLE: The "researcher-facing handshake". This document defines the complete public
surface of the corvus_corone library as experienced by the scientist calling
`import corvus_corone as cc`. It is the single authoritative source for every function
signature, view object field, exception, and CLI command that a caller can depend on.
Implementors of IMPL-017 read this document first; the interface-contracts describe what
happens internally to fulfil these guarantees.

NARRATIVE POSITION:
  docs/03-technical-contracts/02-interface-contracts/01-index.md (internal)
  → 04-public-api-contract.md (external surface, THIS FILE)
  → researcher code, tutorials, contribution guides

CONNECTS TO:
  → docs/03-technical-contracts/02-interface-contracts/01-index.md §1–§5 :
      facade delegates to Problem, Algorithm, Runner, Analyzer, Repository interfaces
  → docs/03-technical-contracts/01-data-format/ :
      view objects here are distinct from the storage entities defined there; §2 of that
      document defines the canonical on-disk/DB schemas; view objects here are read-only
      projections for callers
  → docs/03-technical-contracts/03-metric-taxonomy/01-index.md :
      metric_id keys used in ResultAggregate.metrics come from this taxonomy
  → docs/GLOSSARY.md : all capitalised terms (Study, Experiment, Run, Budget, etc.) are
      defined there and are used here with their exact glossary meanings
  → REF-TASK-0037 : the task that produced this document

GLOSSARY: All terms from docs/GLOSSARY.md apply. Use exact glossary terms.
-->

---

## Audience and Scope

This document is written for **researchers** — scientists and engineers who write Python code
of the form:

```python
import corvus_corone as cc

study = cc.create_study(
    name="My Benchmark Study",
    research_question="Does Algorithm X outperform Algorithm Y on noisy functions?",
    problem_ids=["sphere-d10-noise-gaussian-0.1", "rastrigin-d10-noiseless"],
    algorithm_ids=["cma-es-default", "nelder-mead-default"],
    repetitions=30,
    budget=10_000,
)
experiment = cc.run(study.id)
aggregates = cc.get_result_aggregates(experiment.id)
```

It specifies every function the caller can invoke, every view object those functions return,
the exceptions that may be raised, and the CLI commands available on the command line.

**This document does NOT cover:**

- How any function is implemented internally.
- The storage schemas for Study, Experiment, Run, PerformanceRecord, and ResultAggregate
  entities — those are specified in `docs/03-technical-contracts/01-data-format/`.
- The Problem, Algorithm, Runner, Analyzer, and Repository interfaces — those are specified
  in `docs/03-technical-contracts/02-interface-contracts/`.
- Metric definitions — those are specified in
  `docs/03-technical-contracts/03-metric-taxonomy/01-index.md`.

Implementors of IMPL-017 (the facade module) must satisfy every contract stated here. The
contracts in `02-interface-contracts/` govern how they do so internally.

---

## Design Decisions

The following five design questions arose during specification. Each decision is recorded
here with its rationale so that future contributors understand why the surface looks the way
it does and do not reopen these questions without cause.

### DQ-1: `create_study()` — Flat Parameters (Decided)

**Question:** Should `create_study()` accept a nested `experimental_design` dict (mirroring
the storage schema in `01-data-format/04-study.md`) or flat keyword arguments?

**Decision: Flat keyword arguments.**

The function signature uses:

```python
cc.create_study(
    *,
    problem_ids: list[str],
    algorithm_ids: list[str],
    repetitions: int,
    budget: int,
    ...
)
```

The arguments `repetitions` and `budget` are direct keyword arguments. There is no
`experimental_design` wrapper dict. The parameter names are `problem_ids` and
`algorithm_ids` (not `problem_instance_ids` / `algorithm_instance_ids`). The V1
stopping criterion is always `budget_exhausted`; no `stopping_criteria` parameter is
exposed. The budget allocation is an integer `budget`; no `budget_allocation` string is
exposed.

**Rationale:** Flat parameters are more Pythonic, fully discoverable via IDE completion and
`help()`, and individually validatable with precise error messages. The `experimental_design`
wrapper adds one nesting level with no benefit in V1; it would force callers to construct a
dict to pass to the function instead of using keyword arguments directly. If V2 introduces
variable budget allocation strategies, a separate keyword argument (`budget_allocation:
str`) can be added without breaking existing callers.

---

### DQ-2: `update_study()` — Takes `study_id: str` (Decided)

**Question:** Should `update_study()` accept a `Study` view object as its first argument
(to mirror the update-by-value pattern used in some ORMs) or a `study_id: str`?

**Decision: `study_id: str`.**

```python
cc.update_study(study_id: str, **fields) -> None
```

**Rationale:** The facade is intentionally stateless — it holds no in-memory Study objects
between calls. All operations identify their subject by ID and fetch the current state from
the repository internally. This is consistent with every other function: `cc.run(study_id)`,
`cc.get_experiment(experiment_id)`, `cc.get_runs(experiment_id)`, and so on all take ID
strings. Passing a `Study` object would require the caller to retain and pass stale objects,
creating a category of "stale object" bugs that do not exist with the ID-based API.

Note: `update_study()` modifies a Study in `"draft"` status and raises
`StudyAlreadyLockedError` once `cc.lock_study()` has been called. The two-phase lifecycle is
recorded in ADR-013: locking is the moment pre-registration takes effect, and it is a
deliberate call rather than a side effect of construction.

---

### DQ-3: `ResultAggregate` — Field Names and `MetricStatistics` Object (Decided)

**Question (field names):** Should `ResultAggregate` use `.problem_id` / `.algorithm_id` or
`.problem_instance_id` / `.algorithm_instance_id`?

**Decision: `.problem_id` and `.algorithm_id`.**

**Rationale:** These names are consistent with `Run.problem_id` and `Run.algorithm_id`. The
`_instance_` infix adds no disambiguation value at the public API level (callers interact
with IDs, not with ProblemInstance storage entities) and would create inconsistency within
the same API surface.

**Question (metric statistics shape):** Should `agg.metrics["QUALITY-BEST_VALUE_AT_BUDGET"]`
return a plain `dict`, a `dict` with a `.statistics` sub-dict, or a named object?

**Decision: A named `MetricStatistics` object** with attributes `.mean`, `.median`,
`.stdev`, `.q25`, `.q75`.

```python
quality = agg.metrics["QUALITY-BEST_VALUE_AT_BUDGET"]
print(quality.median)
iqr = quality.q75 - quality.q25
```

**Rationale:** Named attributes are refactor-safe (renaming a key in a dict is a silent
breaking change; renaming an attribute causes an `AttributeError` at the call site),
IDE-discoverable via autocomplete, and align with the view object pattern used throughout
this API. Plain dicts are inappropriate for a public API used interactively because they
require callers to remember string keys and offer no type-checker support.

---

### DQ-4: `Experiment.run_ids: list[str]` — Lazy Loading (Decided)

**Question:** Should the `Experiment` view object embed a list of `Run` objects or hold only
a list of run ID strings?

**Decision: `Experiment.run_ids: list[str]`** for lightweight access; full `Run` objects via
`cc.get_runs(experiment_id)`.

**Rationale:** An Experiment in a study with 30 repetitions × 10 problems × 5 algorithms
contains 1 500 Runs. Embedding all Run objects in the Experiment view would make every
`cc.get_experiment()` call load 1 500 objects regardless of whether the caller needs them.
The lazy-loading pattern — IDs in the view object, full objects on an explicit secondary
call — avoids this overhead and is consistent with every other facade function taking IDs.

---

### DQ-5: `Report.report_type`; Exception Namespace via Module Re-Export (Decided)

**Question (Report field):** Should the Report view object expose `.type` or `.report_type`?

**Decision: `Report.report_type`.**

**Rationale:** `type` is a Python builtin. Shadowing it as a dataclass attribute causes
confusion in IDEs, type checkers, and interactive sessions (e.g., `type(report)` becomes
ambiguous in code that also uses `report.type`). The attribute name `report_type` is
unambiguous and consistent with the naming pattern used in this codebase.

**Question (exception namespace):** Should callers be required to write
`from corvus_corone.exceptions import StudyAlreadyLockedError` or should `cc.StudyAlreadyLockedError`
work after `import corvus_corone as cc`?

**Decision: Module-level re-export** — both forms work.

Exceptions are defined in `corvus_corone.exceptions` and re-exported from
`corvus_corone.__init__`. The canonical usage is:

```python
import corvus_corone as cc
try:
    cc.update_study(study_id, name="New Name")
except cc.StudyAlreadyLockedError:
    ...
```

The explicit import also works:
```python
from corvus_corone.exceptions import StudyAlreadyLockedError
```

**Rationale:** Researchers use `import corvus_corone as cc`; requiring a separate import
for exceptions adds friction and creates a two-namespace mental model. Re-exporting from
`__init__` is a standard Python library pattern (see `requests.exceptions` which also
re-exports from the top-level `requests` namespace).

---

## View Objects

View objects are **frozen dataclasses** — immutable, read-only snapshots returned by facade
functions. They are **not** the storage entities defined in
`docs/03-technical-contracts/01-data-format/`. The storage entities contain fields used for
internal bookkeeping (version, platform metadata, created_by, created_at, etc.) that are
not exposed to callers. View objects present only the fields a researcher needs to interact
with the API.

All view objects are importable from the top-level package:

```python
from corvus_corone import Study, Experiment, Run, ResultAggregate, MetricStatistics, Report
from corvus_corone import ProblemInstanceSummary, AlgorithmInstanceSummary
```

---

### ProblemInstanceSummary

A lightweight summary of a registered problem instance, returned by `cc.list_problems()`
and `cc.get_problem()`.

```python
@dataclass(frozen=True)
class ProblemInstanceSummary:
    id: str
    name: str
    dimensions: int
    noise_level: str
```

| Field | Type | Description |
|---|---|---|
| `id` | `str` | Stable identifier for this problem instance. Pass this value as an element of `problem_ids` in `cc.create_study()`. |
| `name` | `str` | Human-readable display name (e.g., `"Sphere d=10 Gaussian noise σ=0.1"`). |
| `dimensions` | `int` | Number of decision variables (search space dimensionality). Always ≥ 1. |
| `noise_level` | `str` | Describes the noise model applied to objective evaluations. Format: `"<type>_<param>"` for noisy problems (e.g., `"gaussian_0.1"`, `"uniform_0.05"`) or `"none"` for deterministic problems. |

**Notes:**

- `id` values are assigned by the problem registry and are stable across library versions
  unless a breaking change to the problem definition forces a new registration. The metric
  taxonomy document and problem registry documents specify the naming convention.
- `dimensions` is the declared dimensionality of the problem instance. It does not
  vary at runtime.
- `noise_level` is a structured string, not an enum, to allow future noise models without
  a library update. Callers must not parse it programmatically in V1; it is for display
  and filtering only.
- **Derivation, decided 2026-09-10 (REF-TASK-0066):** when the storage entity's
  `objective.noise_level == "deterministic"`, the view's `noise_level` is `"none"`. When
  `"stochastic"`, the Response Mapper parses `objective.noise_characterization`
  (`"<type> σ=<param>"`, e.g. `"gaussian σ=0.1"`) and re-renders it as `"<type>_<param>"` (e.g.
  `"gaussian_0.1"`) — replacing the space and `σ=` with an underscore. This is why the storage
  schema needed a structured `noise_characterization` field at all: there was nothing to parse
  before it existed.

**Distinction from storage entity:** The storage entity `ProblemInstance` (defined in
`docs/03-technical-contracts/01-data-format/02-problem-instance.md`) additionally contains
`version`, `provenance`, `code_reference`, `parameter_schema`, `created_at`, and
`created_by`. These fields are omitted from `ProblemInstanceSummary` because they are
not relevant to a researcher selecting problems for a study.

---

### AlgorithmInstanceSummary

A lightweight summary of a registered algorithm instance, returned by
`cc.list_algorithms()` and `cc.get_algorithm()`.

```python
@dataclass(frozen=True)
class AlgorithmInstanceSummary:
    id: str
    name: str
    algorithm_family: str
    configuration_justification: str
```

| Field | Type | Description |
|---|---|---|
| `id` | `str` | Stable identifier for this algorithm instance. Pass this value as an element of `algorithm_ids` in `cc.create_study()`. |
| `name` | `str` | Human-readable display name (e.g., `"CMA-ES default configuration"`). |
| `algorithm_family` | `str` | The family or class of the algorithm (e.g., `"evolution_strategy"`, `"direct_search"`, `"bayesian_optimization"`). Used for filtering via `cc.list_algorithms(family=...)`. |
| `configuration_justification` | `str` | Free-text explanation of why this particular parameter configuration was chosen for this algorithm instance. Required by the scientific practice contracts (Principle 16). |

**Notes:**

- `id` values are stable across library versions unless the algorithm's behaviour changes
  in a way that makes historical comparisons invalid, in which case a new instance is
  registered.
- `configuration_justification` must not be empty. The registry rejects algorithm
  instances with an empty justification at registration time.

**Distinction from storage entity:** The storage entity `AlgorithmInstance` (defined in
`docs/03-technical-contracts/01-data-format/03-algorithm-instance.md`) additionally contains
`version`, `code_reference`, `parameter_schema`, `hyperparameter_values`, `created_at`,
and `created_by`. These fields are omitted from `AlgorithmInstanceSummary`.

---

### Study

A complete snapshot of a study's configuration, returned by `cc.create_study()`.

```python
@dataclass(frozen=True)
class Study:
    id: str
    name: str
    research_question: str
    problem_ids: list[str]
    algorithm_ids: list[str]
    repetitions: int
    budget: int
    root_seed: int | None
    sampling_strategy: str
    improvement_epsilon: float | None
    pre_registered_hypotheses: list[dict]
    status: str
```

| Field | Type | Description |
|---|---|---|
| `id` | `str` | Stable UUID-format identifier. Pass to `cc.run(study_id)` and `cc.update_study(study_id, ...)`. |
| `name` | `str` | Human-readable title provided by the researcher at creation. |
| `research_question` | `str` | The motivating scientific question, free text, provided by the researcher at creation. |
| `problem_ids` | `list[str]` | Ordered list of problem instance IDs included in this study, matching the values passed to `cc.create_study()`. |
| `algorithm_ids` | `list[str]` | Ordered list of algorithm instance IDs included in this study. |
| `repetitions` | `int` | Number of independent Runs per (problem, algorithm) pair. Always ≥ 1. |
| `budget` | `int` | Maximum number of objective function evaluations per Run. Always ≥ 1. |
| `root_seed` | `int \| None` | Root of the Study's `SeedSequence`; every Run seed is spawned from this one integer in run-plan order (ADR-017). `None` on a draft Study — chosen automatically at `cc.lock_study()` (ADR-017), never by the researcher (FR-09); archiving it alone is sufficient to reproduce every Run seed. Retracted `seed_strategy` (`"sequential"`/`"random"`/`"latin-hypercube"`) 2026-09-10, REF-TASK-0064 — none of its three values had operational content left after ADR-017 fixed the mechanism unconditionally. |
| `sampling_strategy` | `str` | Identifier of the PerformanceRecord sampling strategy (e.g., `"log_scale_plus_improvement"`). |
| `improvement_epsilon` | `float \| None` | Minimum improvement required to trigger an improvement PerformanceRecord. `None` means strict inequality (any improvement is recorded). |
| `pre_registered_hypotheses` | `list[dict]` | Hypotheses declared before data collection. Each dict has `"hypothesis"` (str), `"test_type"` (str) and `"metric_id"` (str) keys. Never empty (ADR-021). |
| `status` | `str` | `"draft"` after `create_study()`, `"locked"` after `cc.lock_study()`. Pre-registration fields are immutable once locked (ADR-013). |

**Notes:**

- `status` is `"draft"` until `cc.lock_study()` is called. The field exists so that callers can assert this
  and so that future versions can introduce a `"draft"` pre-lock status without removing
  the field.
- The `budget` field corresponds to `experimental_design.budget_allocation` in the storage
  schema but is presented as a plain integer at the public API level, because V1 supports
  only uniform budget allocation.
- `pre_registered_hypotheses` is never `None` and never empty (ADR-021). Every Study carries at
  least one hypothesis; an exploratory Study declares one with `"test_type": "none"`. Callers
  therefore never need a `None`-check or an empty-list branch.

**Distinction from storage entity:** The storage entity `Study` (defined in
`docs/03-technical-contracts/01-data-format/04-study.md`) additionally contains `version`,
`research_question_tags`, `experimental_design.stopping_criteria`,
`experimental_design.budget_allocation`, `log_scale_schedule`, `max_records_per_run`,
`created_by`, and `created_at`. These fields are omitted from the view object or folded
into simpler fields (`budget` from `experimental_design`). The storage entity's
`problem_instance_ids`/`algorithm_instance_ids` are also renamed to `problem_ids`/`algorithm_ids`
on this view object — noted explicitly 2026-09-10, REF-TASK-0066, for the same reason DQ-3 states
one for `ResultAggregate`'s rename: the `_instance_` infix adds no disambiguation at the public
API level, where callers interact with IDs, not with storage entities directly.

---

### Experiment

A snapshot of an experiment's execution status, returned by `cc.run()` and
`cc.get_experiment()`.

```python
@dataclass(frozen=True)
class Experiment:
    id: str
    study_id: str
    status: str
    run_ids: list[str]
```

| Field | Type | Description |
|---|---|---|
| `id` | `str` | UUID-format identifier. Pass to `cc.get_runs()`, `cc.get_result_aggregates()`, `cc.generate_reports()`, and `cc.export_raw_data()`. |
| `study_id` | `str` | ID of the Study that this Experiment realises. |
| `status` | `str` | Execution status. One of `"running"`, `"completed"`, `"failed"`. |
| `run_ids` | `list[str]` | Ordered list of Run IDs belonging to this Experiment. May be empty while the Experiment is in `"running"` status. To retrieve full Run objects, call `cc.get_runs(experiment.id)`. |

**Notes:**

- An Experiment returned by `cc.run()` has `status="completed"` once every Run in the plan has
  been attempted, including when some Runs failed (ADR-027). `"failed"` marks an Experiment that
  could not proceed at all, whose error propagates from `cc.run()` rather than being returned.
  `"running"` is never returned in V1: `cc.run()` is synchronous and returns only a
  terminal-status Experiment.
- `run_ids` contains IDs in the order the Runs were created. The length equals
  `repetitions × len(problem_ids) × len(algorithm_ids)` for a completed Experiment.

**Distinction from storage entity:** The storage entity `Experiment` (defined in
`docs/03-technical-contracts/01-data-format/05-experiment.md`) additionally contains
`platform`, `started_at`, `completed_at`, `software_environment`, and
`reproducibility_hash`. These fields are omitted from the view object.

---

### Run

A record of a single algorithm execution on a single problem instance with a single seed,
returned as part of `cc.get_runs()`.

```python
@dataclass(frozen=True)
class Run:
    id: str
    experiment_id: str
    problem_id: str
    algorithm_id: str
    seed: int
    budget_used: int
    status: str
    failure_reason: str | None
```

| Field | Type | Description |
|---|---|---|
| `id` | `str` | UUID-format identifier for this Run. |
| `experiment_id` | `str` | ID of the Experiment this Run belongs to. |
| `problem_id` | `str` | ID of the problem instance that was evaluated. Matches an element of `Study.problem_ids`. |
| `algorithm_id` | `str` | ID of the algorithm instance that was run. Matches an element of `Study.algorithm_ids`. |
| `seed` | `int` | The random seed used for this Run. Uniqueness within an Experiment is enforced; a `SeedCollisionError` is raised at execution time if a duplicate would occur. |
| `budget_used` | `int` | Actual number of objective function evaluations consumed. Always ≤ `Study.budget`. |
| `status` | `str` | `"completed"` if the Run finished within budget, `"budget_exhausted"` if it consumed its full budget without an earlier stopping condition (added 2026-09-10, REF-TASK-0066 — the view previously listed only two of the storage entity's three `Run.status` values; `budget_exhausted` was silently unmapped), or `"failed"` if an unrecoverable error occurred. `"completed"` and `"budget_exhausted"` are both successful terminations for `n_runs`/`MetricStatistics` purposes (`ResultAggregate`, above) — only `"failed"` is excluded. |
| `failure_reason` | `str \| None` | Human-readable description of why the Run failed. `None` for completed Runs. |

**Notes:**

- `budget_used` may be less than `Study.budget` if the algorithm terminated early (e.g.,
  converged before exhausting the budget). It is never greater than `Study.budget`.
- `failure_reason` is a diagnostic string intended for human reading, not for programmatic
  parsing. Its exact format is not part of this contract and may change between versions.
- A Run with `status="failed"` is still included in `cc.get_runs()`. Callers should filter
  by `status` if they want only successful Runs.

**Distinction from storage entity:** The storage entity `Run` (defined in
`docs/03-technical-contracts/01-data-format/06-run.md`) additionally contains
`started_at`, `completed_at`, `platform_snapshot`, `cap_reached_at_evaluation`, and a
reference to the PerformanceRecord collection. PerformanceRecords are not exposed via the
public API in V1; raw data is accessed via `cc.export_raw_data()`. The storage entity's
`problem_instance_id`/`algorithm_instance_id` are also renamed to `problem_id`/`algorithm_id` on
this view object — noted explicitly 2026-09-10, REF-TASK-0066, for the same reason as `Study`'s
rename, above.

---

### MetricStatistics

A set of summary statistics for a single metric across all Runs within one
(problem, algorithm) cell of an Experiment. Accessed as values in
`ResultAggregate.metrics`.

```python
@dataclass(frozen=True)
class MetricStatistics:
    mean: float | None
    median: float | None
    stdev: float | None
    q25: float | None
    q75: float | None
```

| Field | Type | Description |
|---|---|---|
| `mean` | `float \| None` | Arithmetic mean of the metric value across all non-failed Runs in the cell. `None` if this metric's `statistics` (→ `08-result-aggregate.md`) does not include a `mean` key. |
| `median` | `float \| None` | Median (50th percentile) of the metric value across all non-failed Runs in the cell. `None` if not in this metric's `statistics`. |
| `stdev` | `float \| None` | Sample standard deviation (N−1 denominator). `0.0` if only one Run contributed. `None` if not in this metric's `statistics`. |
| `q25` | `float \| None` | 25th percentile (first quartile) of the metric value distribution. `None` if not in this metric's `statistics`. |
| `q75` | `float \| None` | 75th percentile (third quartile) of the metric value distribution. `None` if not in this metric's `statistics`. |

**Notes:**

- All statistics are computed over non-failed Runs only. If all Runs in a cell failed,
  the corresponding `ResultAggregate` is not created and does not appear in
  `cc.get_result_aggregates()`.
- The inter-quartile range is `q75 - q25`. This is intentionally not a pre-computed field
  to keep the object minimal.
- `stdev` uses the sample standard deviation (Bessel's correction, N−1 denominator) for
  consistency with statistical practice. For a single Run, `stdev=0.0`.
- **`None` fields, decided 2026-09-10 (REF-TASK-0066).** The storage entity's
  `AggregateValue.statistics` (→ `01-data-format/08-result-aggregate.md` §2.7) is an open map
  whose allowed keys are metric-defined — not every metric computes all five of
  `mean`/`median`/`stdev`/`q25`/`q75` (e.g. `RELIABILITY-SUCCESS_RATE`'s statistics are
  `success_rate` and a count, not a distribution). The Response Mapper populates only the fields
  the metric's `statistics` map actually contains and leaves the rest `None`, rather than
  widening `MetricStatistics` into an open map itself (which would have given up the
  refactor-safety DQ-3 chose named attributes for). **Every field of `MetricStatistics` may be
  `None`. A caller must check before using any field**, exactly as `ResultAggregate.metrics` is
  already documented to require `.get(metric_id)` plus a `None` check for the whole object one
  level up.

**Typical usage:**

```python
aggregates = cc.get_result_aggregates(experiment_id)
for agg in aggregates:
    quality = agg.metrics.get("QUALITY-BEST_VALUE_AT_BUDGET")
    if quality is not None and quality.median is not None and quality.q75 is not None and quality.q25 is not None:
        print(f"{agg.problem_id} / {agg.algorithm_id}: "
              f"median={quality.median:.4f}, IQR={quality.q75 - quality.q25:.4f}")
```

---

### ResultAggregate

Aggregated metric statistics for one (problem, algorithm) cell of an Experiment, returned
by `cc.get_result_aggregates()`.

```python
@dataclass(frozen=True)
class ResultAggregate:
    id: str
    experiment_id: str
    problem_id: str
    algorithm_id: str
    n_runs: int
    metrics: dict[str, MetricStatistics]
```

| Field | Type | Description |
|---|---|---|
| `id` | `str` | UUID-format identifier for this ResultAggregate. |
| `experiment_id` | `str` | ID of the Experiment this aggregate belongs to. |
| `problem_id` | `str` | ID of the problem instance this aggregate covers. |
| `algorithm_id` | `str` | ID of the algorithm instance this aggregate covers. |
| `n_runs` | `int` | Number of non-failed Runs (`status` `completed` or `budget_exhausted`) for this cell — the aggregate-level denominator, not a per-metric count (see `MetricStatistics`' `None` fields, above, for when a specific metric had fewer contributing Runs than this). May be less than `Study.repetitions` if some Runs failed. |
| `metrics` | `dict[str, MetricStatistics]` | Map from metric ID (as defined in `docs/03-technical-contracts/03-metric-taxonomy/01-index.md`) to a `MetricStatistics` object. Keys follow the format `CATEGORY-METRIC_NAME` (e.g., `"QUALITY-BEST_VALUE_AT_BUDGET"`, `"TIME-EVALUATIONS_TO_TARGET"`). |

**Notes:**

- A `ResultAggregate` is created for each (problem_id, algorithm_id) pair in the
  Experiment for which at least one Run completed successfully.
- The set of metric IDs present in `metrics` depends on which metrics are applicable to
  the problem type and which Runs produced sufficient data. Not all metrics are guaranteed
  to be present for every aggregate. Callers should use `agg.metrics.get(metric_id)` and
  handle `None`.
- Metric IDs are the stable identifiers from the metric taxonomy. They do not change
  between versions; if a metric is deprecated, it is removed from new aggregates but
  the ID is preserved in the taxonomy document.

**Distinction from storage entity:** The storage entity `ResultAggregate` (defined in
`docs/03-technical-contracts/01-data-format/08-result-aggregate.md`) stores metrics as a
flat list of `{metric_id, aggregate_value, n_runs}` records. The view object groups all
metrics for a (problem, algorithm) cell into a single object with a `dict[str,
MetricStatistics]` field, which is more convenient for interactive analysis.

---

### Report

A reference to a generated analysis report artifact, returned by
`cc.generate_reports()`.

```python
@dataclass(frozen=True)
class Report:
    id: str
    experiment_id: str
    report_type: str
    artifact_reference: str
    has_limitations_section: bool
```

| Field | Type | Description |
|---|---|---|
| `id` | `str` | UUID-format identifier for this Report. |
| `experiment_id` | `str` | ID of the Experiment this Report covers. |
| `report_type` | `str` | Audience for this report. `"researcher"` — full statistical detail including confidence intervals, effect sizes, and hypothesis test results. `"practitioner"` — summary of findings oriented toward practitioners, without raw statistical tables. |
| `artifact_reference` | `str` | Absolute file path to the generated report file (HTML or PDF). The file is guaranteed to exist at this path at the time `cc.generate_reports()` returns. |
| `has_limitations_section` | `bool` | `True` if the report includes a limitations section (required when `improvement_epsilon` is non-null or `max_records_per_run` was set; automatically `True` in those cases). |

**Notes:**

- `report_type` is intentionally a `str` rather than an enum to allow future report
  audience types without a breaking API change.
- `artifact_reference` is an absolute path. Callers should not construct it from parts;
  use it as-is to open or display the report.
- A call to `cc.generate_reports()` always returns exactly two `Report` objects — one
  with `report_type="researcher"` and one with `report_type="practitioner"`.
- `has_limitations_section` reflects the generated content; callers can use it to decide
  whether to surface a warning to end users.

**Distinction from storage entity:** The storage entity `Report` (defined in
`docs/03-technical-contracts/01-data-format/09-report.md`) additionally contains
`content_format`, `generated_at`, `generator_version`, `schema_version`, and (added
2026-09-10, REF-TASK-0056) `scope`. These fields are omitted from the view object; the
scope is instead visible pre-rendered inside the report artifact itself (the mandatory
Scope Statement section, `03-report-format-spec.md`).

---

### VerificationReport

The result of `cc.verify_experiment()`, added 2026-09-10 (REF-TASK-0054).

```python
@dataclass(frozen=True)
class VerificationIssue:
    run_id: str
    performance_record_id: str | None
    description: str

@dataclass(frozen=True)
class VerificationReport:
    experiment_id: str
    runs_verified: int
    issues: list[VerificationIssue]
```

| Field | Type | Description |
|---|---|---|
| `experiment_id` | `str` | ID of the verified Experiment. |
| `runs_verified` | `int` | Number of Runs checked. |
| `issues` | `list[VerificationIssue]` | Every integrity issue found. Empty if none. |
| `VerificationIssue.run_id` | `str` | ID of the Run the issue was found in. |
| `VerificationIssue.performance_record_id` | `str \| None` | ID of the specific PerformanceRecord at fault, when the issue is record-level (e.g. a missing field). `None` for a Run-level issue (e.g. a ResultAggregate inconsistent with its Run data). |
| `VerificationIssue.description` | `str` | Human-readable description of the issue, matching the form `02-cli-spec.md`'s example output already shows (e.g. `"PerformanceRecord 'xyz-456' missing field 'objective_value'."`). |

**Notes:**

- `cc.verify_experiment()` never raises on finding issues — it is a diagnostic read, not an
  enforcement gate. The CLI maps a non-empty `issues` list to exit code `5` (`02-cli-spec.md`
  §Exit codes); a caller of the Python API decides for itself what a non-empty `issues` list
  means for its workflow.

---

### ExportPreview / ExportResult

Returned by `cc.preview_export()` and `cc.export()`, added 2026-09-10 (REF-TASK-0053). Both wrap
`ManifestItem` (→ `02-interface-contracts/08-ecosystem-bridge-interface.md`).

```python
@dataclass(frozen=True)
class ManifestItem:
    key: str
    severity: str
    blocks_export: bool
    description: str

@dataclass(frozen=True)
class ExportPreview:
    experiment_id: str
    format: str
    manifest: list[ManifestItem]

@dataclass(frozen=True)
class ExportResult:
    experiment_id: str
    format: str
    path: str
    manifest: list[ManifestItem]
```

| Field | Type | Description |
|---|---|---|
| `experiment_id` | `str` | ID of the Experiment exported. |
| `format` | `str` | The target format: `"coco"`, `"iohprofiler"`, or `"nevergrad"`. |
| `manifest` | `list[ManifestItem]` | The full information-loss manifest for this export (NFR-INTEROP-01: never empty). |
| `path` | `str` (`ExportResult` only) | Absolute path to the produced export file(s). |
| `ManifestItem.key` | `str` | e.g. `"LOSS-COCO-05"` — matches `01-data-format/11-interoperability-mappings.md` §4.x. |
| `ManifestItem.severity` | `str` | `"critical"`, `"warning"`, or `"informational"`. |
| `ManifestItem.blocks_export` | `bool` | Whether this item alone prevents `cc.export()` from succeeding without a matching `overrides` entry. Not derivable from `severity` — see `11-interoperability-mappings.md` §4.1.2. |
| `ManifestItem.description` | `str` | Human-readable, matches the corresponding §4.x table row. |

**Notes:**

- `ExportResult.manifest` marks every item `overrides` resolved as `blocks_export=False`, even
  where `cc.preview_export()` would have reported `True` for the same export — it reflects the
  outcome after the caller's overrides were applied, not the pre-override computation.
- This differs from `cc.export_raw_data()` (JSON/CSV), whose return is a single `str` path — raw
  export never loses information because it does not translate into a foreign schema, so it has
  no manifest to report.

---

## Module-Level Functions

All functions are available at the top-level namespace after `import corvus_corone as cc`.
All functions are **synchronous** in V1. None mutates shared state visible to callers.

---

### cc.list_problems()

Returns a list of all registered problem instances, optionally filtered by tags.

**Signature:**

```python
def list_problems(*, tags: list[str] | None = None) -> list[ProblemInstanceSummary]:
```

**Parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `tags` | `list[str] \| None` | No | `None` | If provided, only problem instances that match **all** of the given tags are returned. Tags are free-form strings registered with each problem instance (e.g., `"continuous"`, `"noisy"`, `"multimodal"`, `"d=10"`). If `None`, all registered problem instances are returned. |

**Returns:** `list[ProblemInstanceSummary]` — zero or more problem instance summaries.
The list is ordered by problem instance ID lexicographically. Returns an empty list if no
problems match the filter; never returns `None`.

**Raises:** This function does not raise any application-level exceptions. An empty result
is a valid, non-exceptional outcome.

**Example:**

```python
import corvus_corone as cc

# All registered problems
all_problems = cc.list_problems()

# Only noisy, continuous problems
noisy_continuous = cc.list_problems(tags=["noisy", "continuous"])
for p in noisy_continuous:
    print(f"{p.id}: {p.name} (dim={p.dimensions}, noise={p.noise_level})")
```

---

### cc.list_algorithms()

Returns a list of all registered algorithm instances, optionally filtered by algorithm
family.

**Signature:**

```python
def list_algorithms(*, family: str | None = None) -> list[AlgorithmInstanceSummary]:
```

**Parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `family` | `str \| None` | No | `None` | If provided, only algorithm instances whose `algorithm_family` exactly matches this string are returned. If `None`, all registered algorithm instances are returned. |

**Returns:** `list[AlgorithmInstanceSummary]` — zero or more algorithm instance summaries.
The list is ordered by algorithm instance ID lexicographically. Returns an empty list if no
algorithms match the filter; never returns `None`.

**Raises:** This function does not raise any application-level exceptions.

**Example:**

```python
import corvus_corone as cc

# All registered algorithms
all_algs = cc.list_algorithms()

# Only evolution-strategy family algorithms
es_algs = cc.list_algorithms(family="evolution_strategy")
for alg in es_algs:
    print(f"{alg.id}: {alg.name}")
    print(f"  Justification: {alg.configuration_justification}")
```

---

### cc.get_problem()

Retrieves a single problem instance by ID.

**Signature:**

```python
def get_problem(problem_id: str) -> ProblemInstanceSummary:
```

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `problem_id` | `str` | Yes | The ID of the problem instance to retrieve. Must be a non-empty string. |

**Returns:** `ProblemInstanceSummary` — the problem instance with the given ID.

**Raises:**

| Exception | When |
|---|---|
| `cc.EntityNotFoundError` | No problem instance with `problem_id` exists in the registry. |

**Example:**

```python
import corvus_corone as cc

try:
    problem = cc.get_problem("sphere-d10-noiseless")
    print(f"Name: {problem.name}")
    print(f"Dimensions: {problem.dimensions}")
    print(f"Noise: {problem.noise_level}")
except cc.EntityNotFoundError as e:
    print(f"Problem not found: {e}")
```

---

### cc.register_problem()

> **Added 2026-09-10, REF-TASK-0052.** Closes the gap FR-39 named: UC-04 (contribute a Problem
> Instance) had no function of this facade that realized its registration step.

Registers a new Problem Instance in the Problem Repository, after full field and cross-field
validation (`docs/03-technical-contracts/01-data-format/02-problem-instance.md`).

**Signature:**

```python
def register_problem(problem: dict) -> str:
```

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `problem` | `dict` | Yes | Fields of a Problem Instance record, excluding system-assigned fields (`id`, `schema_version`, `deprecated`, `deprecation_reason`, `superseded_by`, `created_at`, `last_updated`). Required keys: `name`, `version`, `provenance`, `dimensions`, `variables`, `objective` (`{type, noise_level, noise_characterization, known_optimum}` — `noise_characterization` required only if `noise_level == "stochastic"`, added 2026-09-10, REF-TASK-0066), `evaluation` (`{budget_type, default_budget}`), `real_or_synthetic`, `created_by`. Optional keys: `dependencies`, `landscape_characteristics`, `domain`, `source_reference`. See `02-problem-instance.md` §2.1 for the full field table and validation rules. |

**Returns:** `str` — the UUID assigned to the newly registered Problem Instance.

**Raises:**

| Exception | When |
|---|---|
| `cc.ValidationError` | A required field is missing or fails a §2.1 validation rule: `dimensions != len(variables)`; a `ContinuousVariable`/`IntegerVariable`'s `lower >= upper`; a `CategoricalVariable` with fewer than 2 `choices`; `objective.known_optimum` missing while `real_or_synthetic == "synthetic"`; `objective.noise_characterization` missing while `objective.noise_level == "stochastic"`; `source_reference` missing while `provenance` is `adapted_from_*` or `real_ml_task` (UC-04 F1). |

**Message format, decided 2026-09-10 (REF-TASK-0067).** UC-04's F1 already specified list
behaviour — "rejection message lists the missing fields" — distinct from `create_study()`'s
single-first-violation convention (§`cc.create_study()`, above), which fits fewer, more
interdependent parameters. Registration checks many independent fields, so listing all of them
in one rejection saves the researcher from a fix-resubmit-fail cycle per field:

```
Validation error in register_problem(): 2 issue(s):
  - dimensions: declared 10, but 9 variables given
  - variables[3].lower: must be < upper (got lower=5.0, upper=5.0)
```

**Example:**

```python
import corvus_corone as cc

try:
    problem_id = cc.register_problem({
        "name": "Sphere, 10D, Gaussian noise",
        "version": "1.0.0",
        "provenance": "synthetic",
        "dimensions": 10,
        "variables": [
            {"name": f"x{i}", "type": "continuous", "lower": -5.0, "upper": 5.0}
            for i in range(10)
        ],
        "objective": {"type": "minimize", "noise_level": "stochastic", "noise_characterization": "gaussian σ=0.1", "known_optimum": 0.0},
        "evaluation": {"budget_type": "evaluation_count", "default_budget": 10_000},
        "real_or_synthetic": "synthetic",
        "created_by": "researcher@example.org",
    })
    print(f"Registered: {problem_id}")
except cc.ValidationError as e:
    print(f"Invalid problem instance: {e}")
```

**No CLI equivalent in V1.** Registration happens in Python, consistent with `cc.create_study()`
and `cc.lock_study()` (ADR-016).

---

### cc.get_algorithm()

Retrieves a single algorithm instance by ID.

**Signature:**

```python
def get_algorithm(algorithm_id: str) -> AlgorithmInstanceSummary:
```

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `algorithm_id` | `str` | Yes | The ID of the algorithm instance to retrieve. Must be a non-empty string. |

**Returns:** `AlgorithmInstanceSummary` — the algorithm instance with the given ID.

**Raises:**

| Exception | When |
|---|---|
| `cc.EntityNotFoundError` | No algorithm instance with `algorithm_id` exists in the registry. |

**Example:**

```python
import corvus_corone as cc

try:
    alg = cc.get_algorithm("cma-es-default")
    print(f"Name: {alg.name}")
    print(f"Family: {alg.algorithm_family}")
    print(f"Justification: {alg.configuration_justification}")
except cc.EntityNotFoundError as e:
    print(f"Algorithm not found: {e}")
```

---

### cc.register_algorithm()

> **Added 2026-09-10, REF-TASK-0052.** Closes the gap FR-39 named: UC-02 (contribute an Algorithm
> Instance) had no function of this facade that realized its registration step.

Registers a new Algorithm Instance in the Algorithm Registry, after full field validation and,
when `implementation` is given, an interface-conformance check
(`docs/03-technical-contracts/01-data-format/03-algorithm-instance.md`).

**Signature:**

```python
def register_algorithm(algorithm: dict, implementation: type | None = None) -> str:
```

**Parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `algorithm` | `dict` | Yes | — | Fields of an Algorithm Instance record, excluding system-assigned fields (`id`, `schema_version`, `deprecated`, `deprecation_reason`, `superseded_by`, `created_at`). Required keys: `name`, `version`, `algorithm_family`, `hyperparameters`, `configuration_justification`, `code_reference`, `language`, `framework`, `framework_version`, `known_assumptions`, `contributed_by`. Optional keys: `contribution_type` (`"personal"` default, or `"community"` — added 2026-09-10, REF-TASK-0058), `sensitivity_report` (`SensitivityReport` shape, §2.2.1; required if `contribution_type == "community"`). See `03-algorithm-instance.md` §2.2 for the full field table and validation rules. |
| `implementation` | `type \| None` | No | `None` | The Algorithm class itself — added 2026-09-10, REF-TASK-0058, closing the question of how registration obtains something to check against `03-algorithm-interface.md`. UC-02's own flow already has the Author holding this class in their Python session before calling `register_algorithm()`, so passing it directly needs no network fetch or sandboxed import of `code_reference` (which ADR-032 deliberately keeps best-effort and metadata-only). When given, the Instance Validator checks that `implementation` defines all six Algorithm Interface methods (`suggest`, `observe`, `initialize`, `get_supported_variable_types`, `get_parameter_schema`, `get_metadata`) as callables. When omitted, **no interface check is performed** — this is a real, stated loss of a check (same shape as `get_parameter_schema()` returning `[]`), not a silent pass. |

**Returns:** `str` — the UUID assigned to the newly registered Algorithm Instance.

**Raises:**

| Exception | When |
|---|---|
| `cc.ValidationError` | A required field is missing; `configuration_justification` is empty (UC-02 F3); `sensitivity_report` is missing while `contribution_type == "community"`, or present but fails its §2.2.1 sub-schema validation; a `hyperparameters` key or value does not conform to `Algorithm.get_parameter_schema()` (UC-02 F4; ADR-015 extension, REF-TASK-0058). |
| `cc.CodeReferenceError` | `code_reference` is not version-pinned by form — a branch name or `HEAD` (UC-02 F2) — or a live resolution attempt was possible and found nothing there. A resolution attempt that could not run at all (no network route) does **not** raise this — registration proceeds with an informational note in `context` (ADR-032). |
| `cc.InterfaceViolationError` | `implementation` was given and is missing one or more of the six required methods (ADR-015; UC-02 F1). Never raised when `implementation` is `None` — there is nothing to check. |

**Message format:** as `cc.register_problem()` — a `ValidationError` lists every `hyperparameters`/
field issue found in one rejection, not only the first (REF-TASK-0067). `CodeReferenceError` and
`InterfaceViolationError` each report their own single condition, since only one of either can
apply per registration attempt.

**Example:**

```python
import corvus_corone as cc

try:
    algorithm_id = cc.register_algorithm(
        {
            "name": "CMA-ES, default hyperparameters",
            "version": "1.0.0",
            "algorithm_family": "CMA-ES",
            "hyperparameters": {"sigma0": 0.5, "popsize": 14},
            "configuration_justification": "Library defaults, widely used as a baseline in the literature.",
            "code_reference": "git+https://github.com/CMA-ES/pycma@r3.3.0",
            "language": "python",
            "framework": "cma",
            "framework_version": "3.3.0",
            "known_assumptions": ["continuous search space"],
            "contributed_by": "researcher@example.org",
            "contribution_type": "personal",
        },
        implementation=MyCMAESAdapter,
    )
    print(f"Registered: {algorithm_id}")
except cc.ValidationError as e:
    print(f"Invalid algorithm instance: {e}")
except cc.CodeReferenceError as e:
    print(f"code_reference malformed or confirmed absent: {e}")
except cc.InterfaceViolationError as e:
    print(f"Does not satisfy the Algorithm Interface: {e}")
```

**No CLI equivalent in V1.** Registration happens in Python, consistent with `cc.create_study()`
and `cc.lock_study()` (ADR-016).

---

### cc.create_study()

Creates a new benchmarking study in status `"draft"`. Fields may still be modified via
`cc.update_study()` until `cc.lock_study()` transitions it to `"locked"`, which is the point at
which pre-registration takes effect (ADR-013).

**Signature:**

```python
def create_study(
    *,
    name: str,
    research_question: str,
    problem_ids: list[str],
    algorithm_ids: list[str],
    repetitions: int,
    budget: int,
    sampling_strategy: str = "log_scale_plus_improvement",
    log_scale_schedule: dict | None = None,
    improvement_epsilon: float | None = None,
    pre_registered_hypotheses: list[dict],
    max_records_per_run: int | None = None,
) -> Study:
```

All parameters are keyword-only (enforced by the leading `*`).

**Parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `name` | `str` | Yes | — | Human-readable title for the study. Must be non-empty. |
| `research_question` | `str` | Yes | — | The motivating scientific question. Must be non-empty. |
| `problem_ids` | `list[str]` | Yes | — | One or more problem instance IDs. Each ID must exist in the registry; a `ValidationError` is raised if any ID is unknown. Must contain at least 1 element. |
| `algorithm_ids` | `list[str]` | Yes | — | One or more algorithm instance IDs. Each ID must exist in the registry. Must contain at least 1 element. |
| `repetitions` | `int` | Yes | — | Number of independent Runs per (problem, algorithm) pair. Must be ≥ 1. |
| `budget` | `int` | Yes | — | Maximum objective function evaluations per Run. Must be ≥ 1. |
| `sampling_strategy` | `str` | No | `"log_scale_plus_improvement"` | Identifier of the PerformanceRecord sampling strategy. Valid values: `"log_scale_plus_improvement"` (default), `"log_scale_only"`, `"every_evaluation"`. See `docs/02-design/02-architecture/01-adr/adr-002-performance-recording-strategy.md`. |
| `log_scale_schedule` | `dict \| None` | No | `None` | Parameters for the log-scale trigger. Fields: `base_points: list[int]` (default `[1, 2, 5]`), `multiplier_base: int` (default `10`). If `None`, the defaults are used. Ignored when `sampling_strategy="every_evaluation"`. |
| `improvement_epsilon` | `float \| None` | No | `None` | Minimum improvement required to trigger an improvement PerformanceRecord. `None` means any strictly better value triggers a record. Non-null values must be scientifically justified and are noted in the Report limitations section automatically. Must be ≥ 0.0 if non-null. |
| `pre_registered_hypotheses` | `list[dict]` | **Yes** | — | Hypotheses declared before data collection. Each dict must have `"hypothesis"` (str), `"test_type"` (str) and `"metric_id"` (str) keys. Must contain at least one entry; `cc.lock_study()` refuses an empty list (ADR-021). For an exploratory Study, declare one hypothesis with `"test_type": "none"`. |
| `max_records_per_run` | `int \| None` | No | `None` | Optional hard cap on PerformanceRecords per Run. `None` means no cap. If set, must be ≥ 1. A cap triggers a limitations note in all generated Reports. |

**Returns:** `Study` — the newly created study. `study.status` is always `"draft"` and
`study.root_seed` is always `None`; call `cc.lock_study()` to pre-register it, which is also the
point at which `root_seed` is chosen (ADR-013, ADR-017).

> **`seed_strategy` retracted 2026-09-10 (REF-TASK-0064).** This function previously accepted a
> `seed_strategy: str = "sequential"` parameter with three valid values (`"sequential"`,
> `"random"`, `"latin-hypercube"`), predating ADR-017. Once ADR-017 fixed seed derivation to one
> unconditional mechanism, none of the three retained operational content — see the note on
> `root_seed` in `01-data-format/04-study.md`. There is no replacement parameter: `root_seed` is
> never researcher-supplied (FR-09), so there is nothing for the caller to pass here.

**Raises:**

| Exception | When |
|---|---|
| `cc.ValidationError` | Any required parameter is missing or invalid. Specific cases: `name` or `research_question` is empty; `problem_ids` or `algorithm_ids` is empty; any ID in `problem_ids` or `algorithm_ids` does not exist in the registry; `repetitions < 1`; `budget < 1`; `sampling_strategy` is not a recognised value; `improvement_epsilon` is non-null and `< 0.0`; `max_records_per_run` is non-null and `< 1`; `log_scale_schedule` contains unrecognised keys or invalid values. |

**Example:**

```python
import corvus_corone as cc

try:
    study = cc.create_study(
        name="CMA-ES vs Nelder-Mead on Noisy Sphere",
        research_question=(
            "Does CMA-ES achieve lower median objective value than Nelder-Mead "
            "at budget 10 000 on the noisy sphere with Gaussian noise σ=0.1?"
        ),
        problem_ids=["sphere-d10-noise-gaussian-0.1"],
        algorithm_ids=["cma-es-default", "nelder-mead-default"],
        repetitions=30,
        budget=10_000,
        pre_registered_hypotheses=[
            {
                "hypothesis": "CMA-ES achieves lower median QUALITY-BEST_VALUE_AT_BUDGET.",
                "test_type": "wilcoxon_signed_rank",
            }
        ],
    )
    print(f"Study created: {study.id}")
    print(f"Status: {study.status}")   # "draft" — call cc.lock_study() to pre-register
except cc.ValidationError as e:
    print(f"Invalid study configuration: {e}")
```

---

### cc.lock_study()

Transitions a Study from `"draft"` to `"locked"`. This is the moment pre-registration takes
effect: after it returns, `problem_ids`, `algorithm_ids`, `repetitions`, `budget`,
`pre_registered_hypotheses`, `sampling_strategy`, `log_scale_schedule` and `improvement_epsilon`
are immutable, and the Study becomes runnable (ADR-013, FR-08). This is also the point at which
`root_seed` is chosen — never by the researcher (FR-09) — and, once chosen, it too is immutable
(ADR-017).

**Signature:**

```python
def lock_study(study_id: str) -> Study:
```

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `study_id` | `str` | Yes | The ID of the draft Study to lock. |

**Returns:** the `Study` view object with `status == "locked"`.

**Raises:**

| Exception | When |
|---|---|
| `cc.EntityNotFoundError` | No Study with `study_id` exists. |
| `cc.StudyAlreadyLockedError` | The Study is already locked. |
| `cc.ValidationError` | The Study is not ready to lock. The message lists every unresolved design decision, not only the first, and states why each is required. An empty `pre_registered_hypotheses` list is reported here (ADR-021). |

**Example:**

```python
import corvus_corone as cc

study = cc.create_study(...)
try:
    study = cc.lock_study(study.id)
except cc.ValidationError as e:
    print(e)   # names every missing decision and the reason it is required
```

**No CLI equivalent in V1.** Study authoring happens in Python; the CLI executes and reports
(ADR-016).

---

### cc.update_study()

Updates fields of an existing Study that is still in `"draft"` status. Once
`cc.lock_study()` has been called the Study is immutable and this function raises
`StudyAlreadyLockedError` (ADR-013).

**Signature:**

```python
def update_study(study_id: str, **fields) -> None:
```

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `study_id` | `str` | Yes | The ID of the study to update. |
| `**fields` | — | No | Field names and new values (e.g., `name="New Name"`). In V1, no field updates are applied; the function always raises before processing any fields. |

**Returns:** `None`

**Raises:**

| Exception | When |
|---|---|
| `cc.StudyAlreadyLockedError` | The Study has already been locked by `cc.lock_study()` and cannot be modified. |
| `cc.EntityNotFoundError` | If `study_id` does not correspond to any existing study (checked before the lock check). |

**Example:**

```python
import corvus_corone as cc

study = cc.create_study(
    name="Initial Name",
    research_question="...",
    problem_ids=["sphere-d10-noiseless"],
    algorithm_ids=["cma-es-default"],
    repetitions=10,
    budget=1000,
)

try:
    cc.update_study(study.id, name="Updated Name")
except cc.StudyAlreadyLockedError:
    print("Cannot update: study is locked.")
    # Expected in V1 — handle gracefully
```

---

### cc.run()

Executes all Runs for a Study and returns the resulting Experiment. This function is
synchronous in V1 — it blocks until all Runs have completed.

**Signature:**

```python
def run(study_id: str) -> Experiment:
```

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `study_id` | `str` | Yes | The ID of the Study to execute. The Study must exist and have `status="locked"`. |

**Returns:** `Experiment` — the completed experiment. `experiment.status` is `"completed"` once
every Run in the plan has been attempted, including when individual Runs failed: a failed Run is
recorded with `Run.status="failed"` and the Experiment continues (ADR-027). `"failed"` is
reserved for an Experiment that could not proceed at all — a seed collision, an unavailable
repository — and the error that caused it propagates to the caller (ADR-027).
`experiment.run_ids` is populated with all Run IDs that were created.

**Raises:**

| Exception | When |
|---|---|
| `cc.EntityNotFoundError` | `study_id` does not correspond to any existing Study. |
| `cc.StudyNotLockedError` | The Study identified by `study_id` is still in `"draft"` status. |
| `cc.SeedCollisionError` | A duplicate seed would be assigned to two Runs within the same Experiment. This is a configuration error in the seed strategy; it should not occur with the default `"sequential"` strategy. |
| `cc.StorageError` | The repository becomes unavailable while the Experiment is in progress, so it cannot proceed at all (ADR-027). Added 2026-09-10, REF-TASK-0062. |

**Notes:**

- Individual Run failures (e.g., algorithm crashes, numerical errors) do not cause
  `cc.run()` to raise. They are recorded as `Run.status="failed"` with a
  `Run.failure_reason`, and the Experiment continues. Only the `Experiment.status` field
  reflects the overall outcome.
- `BudgetExhaustedError` is raised internally by `Problem.evaluate()` when a Run's budget
  is consumed; it is caught by the Runner and recorded as a normal Run completion (not a
  failure). It does not propagate to the caller of `cc.run()`.
- The total number of Runs created is `repetitions × len(problem_ids) × len(algorithm_ids)`.

**Example:**

```python
import corvus_corone as cc

study = cc.create_study(
    name="My Study",
    research_question="...",
    problem_ids=["sphere-d10-noiseless"],
    algorithm_ids=["cma-es-default"],
    repetitions=30,
    budget=10_000,
)

try:
    experiment = cc.run(study.id)
    print(f"Experiment {experiment.id}: {experiment.status}")
    print(f"Runs: {len(experiment.run_ids)}")
except cc.EntityNotFoundError:
    print("Study not found.")
except cc.SeedCollisionError as e:
    print(f"Seed collision detected: {e}")
```

---

### cc.get_experiment()

Retrieves an Experiment by ID.

**Signature:**

```python
def get_experiment(experiment_id: str) -> Experiment:
```

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `experiment_id` | `str` | Yes | The ID of the Experiment to retrieve. |

**Returns:** `Experiment` — the experiment with the given ID.

**Raises:**

| Exception | When |
|---|---|
| `cc.EntityNotFoundError` | No Experiment with `experiment_id` exists. |

**Example:**

```python
import corvus_corone as cc

try:
    experiment = cc.get_experiment("3f2e1a00-...")
    print(f"Status: {experiment.status}")
    print(f"Runs: {len(experiment.run_ids)}")
except cc.EntityNotFoundError:
    print("Experiment not found.")
```

---

### cc.get_runs()

Retrieves all Runs belonging to an Experiment.

**Signature:**

```python
def get_runs(experiment_id: str) -> list[Run]:
```

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `experiment_id` | `str` | Yes | The ID of the Experiment whose Runs to retrieve. |

**Returns:** `list[Run]` — all Runs belonging to the Experiment, ordered by Run ID
lexicographically. Includes both `"completed"` and `"failed"` Runs. Returns an empty list
if the Experiment has no Runs (e.g., execution has not started); never returns `None`.

**Raises:**

| Exception | When |
|---|---|
| `cc.EntityNotFoundError` | No Experiment with `experiment_id` exists. |

**Example:**

```python
import corvus_corone as cc

runs = cc.get_runs(experiment_id)
completed = [r for r in runs if r.status == "completed"]
failed = [r for r in runs if r.status == "failed"]

print(f"Completed: {len(completed)}, Failed: {len(failed)}")

for r in failed:
    print(f"  Run {r.id} failed: {r.failure_reason}")
```

---

### cc.get_result_aggregates()

Retrieves all ResultAggregates computed for an Experiment.

**Signature:**

```python
def get_result_aggregates(experiment_id: str) -> list[ResultAggregate]:
```

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `experiment_id` | `str` | Yes | The ID of the Experiment whose aggregates to retrieve. |

**Returns:** `list[ResultAggregate]` — one `ResultAggregate` per (problem_id, algorithm_id)
cell for which at least one Run completed successfully. The list is ordered by
(problem_id, algorithm_id) lexicographically. Returns an empty list if no aggregates have
been computed yet; never returns `None`.

**Raises:**

| Exception | When |
|---|---|
| `cc.EntityNotFoundError` | No Experiment with `experiment_id` exists. |

**Example:**

```python
import corvus_corone as cc

aggregates = cc.get_result_aggregates(experiment_id)
for agg in aggregates:
    quality = agg.metrics.get("QUALITY-BEST_VALUE_AT_BUDGET")
    if quality is not None:
        print(
            f"problem={agg.problem_id}, algorithm={agg.algorithm_id}, "
            f"n_runs={agg.n_runs}, "
            f"median quality={quality.median:.4f}, "
            f"IQR={quality.q75 - quality.q25:.4f}"
        )
```

---

### cc.generate_reports()

Generates analysis reports for an Experiment and returns references to the generated
artifacts.

**Signature:**

```python
def generate_reports(experiment_id: str) -> list[Report]:
```

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `experiment_id` | `str` | Yes | The ID of the Experiment for which to generate reports. The Experiment must have `status="completed"`. |

**Returns:** `list[Report]` — exactly two `Report` objects: one with
`report_type="researcher"` and one with `report_type="practitioner"`. Both are guaranteed
to reference existing files at the time the function returns.

**Raises:**

| Exception | When |
|---|---|
| `cc.EntityNotFoundError` | No Experiment with `experiment_id` exists, or the Experiment exists but has no ResultAggregates (i.e., analysis has not been run). |

**Notes:**

- Reports are regenerated on each call. If reports already exist for the Experiment, they
  are overwritten.
- The report for `report_type="researcher"` includes full statistical tables, confidence
  intervals, effect sizes, hypothesis test results, and (if applicable) a limitations
  section.
- The report for `report_type="practitioner"` includes a plain-language summary of
  findings without raw statistical tables.
- If `Study.improvement_epsilon` is non-null or `Study.max_records_per_run` is set,
  `has_limitations_section=True` on both reports.

**Example:**

```python
import corvus_corone as cc
import webbrowser

reports = cc.generate_reports(experiment_id)
for report in reports:
    print(f"[{report.report_type}] {report.artifact_reference}")
    if report.report_type == "researcher":
        webbrowser.open(report.artifact_reference)
```

---

### cc.export_raw_data()

Exports all raw PerformanceRecord data for an Experiment to a file.

**Signature:**

```python
def export_raw_data(experiment_id: str, *, format: str = "json") -> str:
```

**Parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `experiment_id` | `str` | Yes | — | The ID of the Experiment whose raw data to export. |
| `format` | `str` | No | `"json"` | Output format. Valid values: `"json"` (a JSON file with one record per PerformanceRecord), `"csv"` (a flat CSV file). Additional formats may be added in future versions. |

**Returns:** `str` — the absolute path to the exported file. The file is guaranteed to exist
at this path at the time the function returns.

**Raises:**

| Exception | When |
|---|---|
| `cc.EntityNotFoundError` | No Experiment with `experiment_id` exists. |
| `cc.UnsupportedFormatError` | `format` is not one of the recognised values (`"json"`, `"csv"`). |
| `cc.ExportValidationError` | The exported data is missing mandatory fields (e.g., `evaluation_number`, `objective_value`, `run_id`). This indicates a data integrity problem in the repository. |

**Example:**

```python
import corvus_corone as cc
import json

try:
    output_path = cc.export_raw_data(experiment_id, format="json")
    print(f"Exported to: {output_path}")

    with open(output_path) as f:
        records = json.load(f)
    print(f"Total PerformanceRecords: {len(records)}")

except cc.UnsupportedFormatError as e:
    print(f"Unknown format: {e}")
except cc.ExportValidationError as e:
    print(f"Data integrity error: {e}")
```

---

### cc.preview_export()

> **Added 2026-09-10, REF-TASK-0053.** The first half of UC-06's two-step export flow: computes
> the information-loss manifest without writing anything, so the Researcher can review it before
> confirming.

Computes, without producing any file, the full information-loss manifest for exporting an
Experiment to an ecosystem platform's format.

**Signature:**

```python
def preview_export(experiment_id: str, format: str) -> ExportPreview:
```

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `experiment_id` | `str` | Yes | The ID of the Experiment to preview an export of. |
| `format` | `str` | Yes | Target ecosystem format: `"coco"`, `"iohprofiler"`, or `"nevergrad"`. |

**Returns:** `ExportPreview` — see §View Objects. `manifest` is never empty (NFR-INTEROP-01).

**Raises:**

| Exception | When |
|---|---|
| `cc.EntityNotFoundError` | No Experiment with `experiment_id` exists. |
| `cc.UnsupportedFormatError` | `format` is not one of the three supported values (UC-06 F1). |
| `cc.ExperimentNotCompleteError` | `experiment.status != "completed"`. |

**Example:**

```python
import corvus_corone as cc

preview = cc.preview_export(experiment.id, format="coco")
for item in preview.manifest:
    marker = "BLOCKS" if item.blocks_export else item.severity
    print(f"[{marker}] {item.key}: {item.description}")
```

---

### cc.export()

> **Added 2026-09-10, REF-TASK-0053.** The second half of UC-06's flow — produces the file, after
> the caller has reviewed `cc.preview_export()`'s manifest and constructed `overrides` for
> whatever it accepts.

Produces an export file in an ecosystem platform's format.

**Signature:**

```python
def export(
    experiment_id: str,
    format: str,
    *,
    overrides: dict[str, Any] | None = None,
) -> ExportResult:
```

**Parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `experiment_id` | `str` | Yes | — | The ID of the Experiment to export. |
| `format` | `str` | Yes | — | Target ecosystem format, as `cc.preview_export()`. |
| `overrides` | `dict[str, Any] \| None` | No | `None` | Losses the caller accepts, keyed by `ManifestItem.key`. `True` for a plain acknowledgement; an item-specific payload where the item needs one — `overrides["LOSS-COCO-05"]` must be a `dict[str, dict[Any, int]]` mapping each categorical variable's name to a `{choice: integer_code}` encoding. |

**Returns:** `ExportResult` — see §View Objects. `path` is guaranteed to exist at the time the
function returns.

**Raises:**

| Exception | When |
|---|---|
| `cc.EntityNotFoundError`, `cc.UnsupportedFormatError`, `cc.ExperimentNotCompleteError` | As `cc.preview_export()`. |
| `cc.ExportValidationError` | A `blocks_export=True` manifest item's `key` is missing from `overrides`, or `overrides["LOSS-COCO-05"]` does not cover every categorical variable present (UC-06 F2). Names every unresolved blocking key, not only the first. |
| `cc.ValidationError` | A mandatory target-format field has no source in the Corvus Corone schema under any override (UC-06 F2). |

**Example:**

```python
import corvus_corone as cc

preview = cc.preview_export(experiment.id, format="coco")
overrides = {}
for item in preview.manifest:
    if item.blocks_export and item.key == "LOSS-COCO-05":
        overrides["LOSS-COCO-05"] = {"kernel": {"rbf": 0, "matern": 1, "linear": 2}}

try:
    result = cc.export(experiment.id, format="coco", overrides=overrides)
    print(f"Exported to: {result.path}")
except cc.ExportValidationError as e:
    print(f"Unresolved losses block this export: {e}")
```

**No CLI equivalent in V1.** Like Study authoring and registration, ecosystem export happens in
Python; `corvus export` (`02-cli-spec.md`) is a separate command scoped to `cc.export_raw_data()`
(JSON/CSV) only.

---

### cc.verify_experiment()

> **Added 2026-09-10, REF-TASK-0054.** Gives `corvus verify` (`02-cli-spec.md`) the facade
> function FR-40 requires every CLI command to delegate to; the command previously named none.

Checks the data integrity of a completed Experiment: that every PerformanceRecord has its
required fields, and that every ResultAggregate is consistent with the Run data it was computed
from.

**Signature:**

```python
def verify_experiment(experiment_id: str) -> VerificationReport:
```

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `experiment_id` | `str` | Yes | The ID of the Experiment to verify. |

**Returns:** `VerificationReport` — always returned, whether or not issues were found. See
§View Objects. Checks performed: (1) every required PerformanceRecord field (§2.6) is present
on every record of every Run; (2) every ResultAggregate's `n_runs` and per-metric statistics are
consistent with the Run records they were computed from.

**Raises:**

| Exception | When |
|---|---|
| `cc.EntityNotFoundError` | No Experiment with `experiment_id` exists. |

**Example:**

```python
import corvus_corone as cc

try:
    report = cc.verify_experiment(experiment.id)
    if report.issues:
        print(f"{len(report.issues)} integrity issues found:")
        for issue in report.issues:
            print(f"  Run {issue.run_id}: {issue.description}")
    else:
        print(f"OK — {report.runs_verified} runs verified, 0 issues.")
except cc.EntityNotFoundError as e:
    print(f"Experiment not found: {e}")
```

---

## Exception Hierarchy

All exceptions are defined in `corvus_corone.exceptions` and re-exported from
`corvus_corone.__init__`. Both import forms work:

```python
import corvus_corone as cc
cc.StudyAlreadyLockedError          # works

from corvus_corone.exceptions import StudyAlreadyLockedError  # also works
```

All exceptions inherit from `corvus_corone.exceptions.CorvusError`, which is the
base class for all library-specific errors. This allows callers to catch all library errors
with a single `except cc.CorvusError` if needed.

**The taxonomy itself is defined once, in**
[`02-interface-contracts/07-cross-cutting-contracts.md`](02-interface-contracts/07-cross-cutting-contracts.md)
§ Error Taxonomy, which ADR-015 made the single authority. This document adopts those names
and does not add to them. The classes a caller of the facade can encounter are:

| Class | Parent | Raised by |
|---|---|---|
| `ValidationError` | `CorvusError` | `cc.create_study()`, `cc.lock_study()`, `cc.register_problem()`, `cc.register_algorithm()` |
| `StudyAlreadyLockedError` | `ValidationError` | `cc.update_study()` |
| `StudyNotLockedError` | `ValidationError` | `cc.run()` on a draft Study |
| `InterfaceViolationError` | `ValidationError` | `cc.register_algorithm()`, when the Algorithm does not satisfy the Algorithm Interface (ADR-015); added 2026-09-10, REF-TASK-0052 |
| `BudgetExhaustedError` | `BudgetError` | `Problem.evaluate()`; caught by the Runner, not propagated to `cc.run()` |
| `SeedCollisionError` | `ReproducibilityError` | `cc.run()` |
| `StorageError` | `CorvusError` | `cc.run()`, if the repository becomes unavailable mid-Experiment (ADR-027: the Experiment ends `"failed"` and the error propagates); added 2026-09-10, REF-TASK-0062 |
| `EntityNotFoundError` | `StorageError` | every `cc.get_*()`, and any function taking an entity ID |
| `SchemaVersionError` | `StorageError` | any repository read of an artifact written under an incompatible schema major |
| `CodeReferenceError` | `IntegrationError` | `cc.register_algorithm()`, when `code_reference` is not version-pinned by form, or a possible live resolution attempt confirms it does not resolve (best-effort — ADR-032); added 2026-09-10, REF-TASK-0052 |
| `UnsupportedFormatError` | `IntegrationError` | `cc.export_raw_data()`, `cc.preview_export()`, `cc.export()` |
| `ExportValidationError` | `IntegrationError` | `cc.export_raw_data()`; `cc.export()`, when a `blocks_export` manifest item is unresolved by `overrides` (added 2026-09-10, REF-TASK-0053) |
| `MetricUndefinedError` | `AnalysisError` | `cc.get_result_aggregates()` when a metric is undefined for the data |
| `RunNotCompleteError` | `AnalysisError` | `cc.get_result_aggregates()`, `cc.generate_reports()` |
| `ExperimentNotCompleteError` | `AnalysisError` | `cc.generate_reports()`; `cc.preview_export()`, `cc.export()` (added 2026-09-10, REF-TASK-0053) |

`CorvusCoroneError`, `NotFoundError` and a single conflated `StudyLockedError` were the names
an earlier draft of this document used. ADR-015 removed all three: the first is a duplicate
root, the second is less precise than `EntityNotFoundError`, and the third cannot distinguish
`StudyNotLockedError` from `StudyAlreadyLockedError`.

---

### StudyAlreadyLockedError

**Inherits from:** `ValidationError`

**Raised by:** `cc.update_study()`

**When:** `cc.lock_study()` has already been called on this Study. A Study is mutable while
its status is `"draft"` and immutable once locked; locking is an explicit act, not a side
effect of creation (ADR-013). The exception signals that the requested mutation arrived after
pre-registration took effect.

**Message format:** `"Study <study_id> is locked and cannot be modified."`

**Caller guidance:** Catch this exception when calling `cc.update_study()` and inform the
user that the Study was locked and its pre-registration fields are now fixed. If the
researcher needs a different configuration, they must call `cc.create_study()` for a new
Study; the locked one stays on record as what was actually pre-registered.

---

### SeedCollisionError

**Inherits from:** `ReproducibilityError`

**Raised by:** `cc.run()`

**When:** A duplicate seed would be assigned to two Runs within the same Experiment. The
seed strategy is expected to generate unique seeds; a collision indicates a misconfiguration
of a custom seed strategy or an edge case in `"random"` mode with a very small seed space.
This exception is not raised with the default `"sequential"` seed strategy.

**Message format:** `"Seed collision detected in Experiment <experiment_id>: seed <seed> would be assigned to multiple Runs."`

**Caller guidance:** If using a custom seed strategy, ensure it generates unique seeds for
`repetitions × len(problem_ids) × len(algorithm_ids)` Runs. If using `"random"`,
the probability of collision is negligible for any realistic repetition count.

---

### BudgetExhaustedError

**Inherits from:** `BudgetError`

**Raised by:** `Problem.evaluate()` internally (the interface method defined in
`docs/03-technical-contracts/02-interface-contracts/02-problem-interface.md`).

**When:** A Run has consumed its full evaluation budget and `Problem.evaluate()` is called
again. This is the normal termination condition for a Run, not an error from the caller's
perspective.

**Propagation:** This exception is caught by the Runner (see
`docs/03-technical-contracts/02-interface-contracts/04-runner-interface.md`) and recorded
as a normal Run completion (`Run.status="completed"` with the budget fully used). It does
**not** propagate to the caller of `cc.run()`. It is documented here because it appears in
the exception hierarchy and may be visible in Runner-level logs.

**Caller guidance:** Callers of `cc.run()` do not need to handle this exception. It is
documented for the benefit of Problem implementors and Runner implementors.

---

### EntityNotFoundError

**Inherits from:** `StorageError`

**Raised by:** `cc.get_problem()`, `cc.get_algorithm()`, `cc.get_experiment()`,
`cc.get_runs()`, `cc.get_result_aggregates()`, `cc.generate_reports()`,
`cc.export_raw_data()`, `cc.update_study()`

**When:** The requested entity does not exist in the repository. The ID passed by the caller
is not associated with any stored entity of the expected type.

**Message format:** `"<EntityType> with id '<id>' not found."`
(e.g., `"Experiment with id '3f2e1a00-...' not found."`)

**Caller guidance:** Verify the ID value. IDs are returned by `create_study()` and `run()`;
they should not be constructed manually. If an ID was stored externally (e.g., in a script),
confirm it was not truncated or modified.

---

### ValidationError

**Inherits from:** `CorvusError`

**Raised by:** `cc.create_study()`

**When:** One or more parameters passed to `create_study()` are invalid. Specific cases:

- `name` or `research_question` is an empty string.
- `problem_ids` or `algorithm_ids` is an empty list.
- Any ID in `problem_ids` does not exist in the problem registry.
- Any ID in `algorithm_ids` does not exist in the algorithm registry.
- `repetitions < 1`.
- `budget < 1`.
- `sampling_strategy` is not one of the recognised values.
- `improvement_epsilon` is non-null and `< 0.0`.
- `max_records_per_run` is non-null and `< 1`.
- `log_scale_schedule` contains unrecognised keys or has values of the wrong type.
- `pre_registered_hypotheses` is empty (ADR-021).
- Any entry in `pre_registered_hypotheses` is missing the required `"hypothesis"`,
  `"test_type"` or `"metric_id"` keys.
- Any entry names a `"test_type"` that is not in `02-statistical-methodology.md` §3 and is not
  `"none"`, or a `"metric_id"` that is not in the metric taxonomy.

**Message format:** `"Validation error in create_study(): <field>: <reason>."`
(e.g., `"Validation error in create_study(): problem_ids: unknown problem id 'foo-bar'."`)

**Caller guidance:** Read the message to identify which parameter is invalid. Fix the
parameter value and retry. If the error mentions an unknown problem or algorithm ID, use
`cc.list_problems()` or `cc.list_algorithms()` to discover valid IDs.

---

### UnsupportedFormatError

**Inherits from:** `IntegrationError`

**Raised by:** `cc.export_raw_data()`

**When:** The `format` argument is not one of the supported values (`"json"`, `"csv"`).

**Message format:** `"Unsupported export format: '<format>'. Supported formats: json, csv."`

**Caller guidance:** Use one of the documented format strings. Do not construct format
strings dynamically from user input without validation.

---

### ExportValidationError

**Inherits from:** `IntegrationError`

**Raised by:** `cc.export_raw_data()`

**When:** During export, one or more PerformanceRecords are missing mandatory fields
(`evaluation_number`, `objective_value`, `run_id`). This indicates a data integrity problem in
the repository — the stored data does not conform to the schema defined in
`docs/03-technical-contracts/01-data-format/07-performance-record.md`.

**Message format:** `"Export validation failed for Experiment '<experiment_id>': Run '<run_id>': PerformanceRecord '<record_id>' is missing field '<field_name>'."`

**Caller guidance:** This exception indicates a bug in the Runner or Repository
implementation, not a caller error. Report it as a bug with the full exception message.
The exported file is not written when this exception is raised; no partial output is
produced.

---

## CLI Command Surface

**Specified elsewhere.** The `corvus` command-line tool is defined in
[`../02-design/02-architecture/03-c4-leve2-containers/02-cli-spec.md`](../02-design/02-architecture/03-c4-leve2-containers/02-cli-spec.md),
which ADR-016 made the authoritative CLI surface: command names, arguments, options, output
format, error message format and exit codes. This document previously carried a second,
independently maintained copy of that surface; the two had already diverged on the exit-code
table, so the copy is removed rather than resynchronised (ADR-012: one definition per subject).

What remains this document's responsibility is the relationship between the two surfaces:

- Every CLI command delegates to a function specified above, takes the same subject in the
  same position, and carries the same name modulo hyphenation (FR-40).
- The CLI is a **subset** of the facade, never a parallel surface. Study authoring
  (`cc.create_study()`, `cc.update_study()`, `cc.lock_study()`) has no command-line form in V1.
- Every CLI error message begins with the exception class name from the taxonomy adopted in
  § Exception Hierarchy above, so a script can identify the failure category without parsing
  prose (FR-41), and the exit code distinguishes failure categories rather than collapsing
  them (FR-42).

---

## Relation to Other Contracts

### Relation to Interface Contracts (`02-interface-contracts/`)

The facade (`corvus_corone`) is a thin coordination layer that delegates to the six
component interfaces defined in
`docs/03-technical-contracts/02-interface-contracts/01-index.md` (added Ecosystem Bridge §7,
2026-09-10, REF-TASK-0053):

| Facade function | Internal interface(s) used |
|---|---|
| `cc.list_problems()`, `cc.get_problem()` | Repository §5 (problem instance registry reads) |
| `cc.register_problem()` | Repository §5 (Problem Instance write) |
| `cc.list_algorithms()`, `cc.get_algorithm()` | Repository §5 (algorithm instance registry reads) |
| `cc.register_algorithm()` | Repository §5 (Algorithm Instance write); Algorithm §2 (`get_parameter_schema()`, interface-conformance check) |
| `cc.create_study()` | Repository §5 (Study write); Problem §1 and Algorithm §2 (ID validation) |
| `cc.update_study()` | Repository §5 (Study read, lock check) |
| `cc.run()` | Runner §3 (orchestrates all Runs); Problem §1 (evaluation); Algorithm §2 (search step) |
| `cc.get_experiment()` | Repository §5 (Experiment read) |
| `cc.get_runs()` | Repository §5 (Run reads) |
| `cc.get_result_aggregates()` | Analyzer §4 (metric computation); Repository §5 (ResultAggregate reads) |
| `cc.generate_reports()` | Analyzer §4 (report generation); Repository §5 (Report write) |
| `cc.verify_experiment()` | Repository §5 (PerformanceRecord, ResultAggregate reads) |
| `cc.export_raw_data()` | Repository §5 (PerformanceRecord reads); export serialization |
| `cc.preview_export()`, `cc.export()` | Ecosystem Bridge §7 (manifest computation, format conversion); Repository §5 (reads) |

The public API contract (this document) specifies **what** each function does and what it
returns. The interface contracts specify **how** those results are produced by the
components. An implementor of IMPL-017 must satisfy both contracts simultaneously.

### Relation to Data Format Specification (`01-data-format/`)

The view objects defined in this document (§ "View Objects") are **not** the storage
entities defined in `docs/03-technical-contracts/01-data-format/`. They are read-only
projections:

| View object | Derived from storage entity |
|---|---|
| `ProblemInstanceSummary` | `ProblemInstance` (`01-data-format/02-problem-instance.md`) |
| `AlgorithmInstanceSummary` | `AlgorithmInstance` (`01-data-format/03-algorithm-instance.md`) |
| `Study` | `Study` (`01-data-format/04-study.md`) |
| `Experiment` | `Experiment` (`01-data-format/05-experiment.md`) |
| `Run` | `Run` (`01-data-format/06-run.md`) |
| `ResultAggregate` / `MetricStatistics` | `ResultAggregate` (`01-data-format/08-result-aggregate.md`) |
| `Report` | `Report` (`01-data-format/09-report.md`) |

Storage entities contain additional bookkeeping fields (versions, timestamps, provenance,
platform metadata) that are intentionally omitted from view objects. Callers should not
expect view objects to expose every field of the corresponding storage entity. If a caller
needs a storage-level field, they must access the repository directly via the Repository
interface, which is outside the scope of the public API.

### Relation to Metric Taxonomy (`03-metric-taxonomy/`)

The `metrics` field of `ResultAggregate` is a `dict[str, MetricStatistics]` whose keys are
metric IDs. All valid metric IDs are defined in
`docs/03-technical-contracts/03-metric-taxonomy/01-index.md`. The format is
`CATEGORY-METRIC_NAME` in `UPPER_SNAKE_CASE` (e.g., `"QUALITY-BEST_VALUE_AT_BUDGET"`,
`"TIME-EVALUATIONS_TO_TARGET"`, `"RELIABILITY-SUCCESS_RATE"`).

Callers must not construct metric ID strings by convention; they should use the IDs exactly
as documented in the taxonomy. Metric IDs are stable identifiers — they do not change once
assigned and are permanent once used in a published study. Display names may change; IDs
must not.

The Analyzer (§4 of the interface contracts) validates that all metric IDs produced by
`compute_metrics()` exist in the taxonomy before writing ResultAggregates. This guarantees
that every key in `ResultAggregate.metrics` is a valid metric ID from the taxonomy.
