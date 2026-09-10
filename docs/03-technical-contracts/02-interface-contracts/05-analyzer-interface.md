# §4 Analyzer Interface

> Index: [01-index.md](01-index.md)

The Analyzer consumes completed Run data and produces Result Aggregates, statistical test
results, and scoped conclusions. It is separate from the Runner — analysis runs after all
Runs in an Experiment are complete.

→ Used by: researcher (via API/reports), Reporting Layer (C2)

**Design decisions recorded here:**
- **Batch analysis.** `analyze()` requires all Runs in the Experiment to be in
  `status="completed"` or `status="failed"` before it is called. Streaming (incremental
  analysis as Runs complete) is not supported in V1. Callers MUST wait for
  `experiment.status == "completed"` before invoking any Analyzer method.
- **Hypothesis enforcement: convention.** Pre-registered hypotheses are recorded in the
  Study and included in the Report's confirmatory section, but the system does not
  technically prevent the researcher from calling `compare()` with hypotheses not listed
  in the Study. Scientific integrity is the researcher's responsibility (MANIFESTO
  Principle 16). The Report explicitly marks which comparisons were pre-registered and
  which were exploratory.

---

### analyze(experiment_id: str, config: AnalysisConfig) → AnalysisReport

**Signature:**
- `experiment_id: str` — ID of a completed Experiment
- `config: AnalysisConfig` — `{ metric_names: list[str], hypothesis_ids: list[str] }`
- returns: `AnalysisReport` — contains Result Aggregates, statistical test results,
  visualizations, and scoped conclusions

**Semantics:**
Runs the three-level analysis (→ 02-statistical-methodology.md) on all completed Runs in the
specified Experiment. Computes metrics for each `(problem, algorithm)` pair, applies the
specified statistical tests, and generates scoped conclusions.

**Preconditions:**
- `experiment.status == "completed"` — raises `ExperimentNotCompleteError` otherwise
- all `metric_names` in `config` are valid entries in 03-metric-taxonomy/01-index.md

**Postconditions:**
- returned `AnalysisReport` contains one `ResultAggregate` per `(problem, algorithm)` pair
- every `ResultAggregate` contains all `metric_names` from `config`
- every conclusion in the report includes an explicit `conclusion_scope` field stating
  which problems and conditions the conclusion applies to (MANIFESTO Principle 3)
- pre-registered hypotheses are marked `"pre_registered": true` in the report;
  any additional comparisons are marked `"pre_registered": false` (exploratory)

**Exceptions:**
- `ExperimentNotCompleteError` — `experiment.status` is not `"completed"`: it is `"planned"`, `"running"` or `"failed"` (`05-experiment.md`)
- `UnknownMetricError` — a `metric_name` in `config` is not in 03-metric-taxonomy/01-index.md

---

### compute_metrics(run_ids: list[str], metric_names: list[str]) → list[ResultAggregate]

**Signature:**
- `run_ids: list[str]` — IDs of completed Runs to aggregate over
- `metric_names: list[str]` — metric names from 03-metric-taxonomy/01-index.md
- returns: `list[ResultAggregate]` — one aggregate per `(problem, algorithm)` group found
  in the specified runs

**Semantics:**
Computes specified metrics for specified Runs. Lower-level than `analyze()`; does not run
statistical tests or generate the full report. Used for partial or custom analysis.

**Preconditions:**
- all `run_ids` reference Runs with `status="completed"`
- all `metric_names` are valid entries in 03-metric-taxonomy/01-index.md

**Postconditions:**
- every `metric_name` from the input is present in every `ResultAggregate` in the output
- `ResultAggregate.n_runs` equals the count of contributing Runs per group

**Exceptions:**
- `UnknownMetricError` — a `metric_name` is not in 03-metric-taxonomy/01-index.md
- `RunNotCompleteError` — a `run_id` references a Run that is not completed

---

### compare(experiment_id: str, algorithm_ids: list[str], metric_name: str, test_config: TestConfig) → StatisticalTestResult

**Signature:**
- `experiment_id: str` — ID of a completed Experiment
- `algorithm_ids: list[str]` — two or more algorithm IDs to compare
- `metric_name: str` — metric name from 03-metric-taxonomy/01-index.md
- `test_config: TestConfig` — `{ test: str, alpha: float }` (e.g., `"wilcoxon"`, `0.05`)
- returns: `StatisticalTestResult` — `{ test_name, test_statistic, p_value, p_value_adjusted, correction_method, effect_size, effect_size_measure, conclusion_scope, pre_registered }`
  - `test_statistic` is the raw statistic value the test produced (e.g. the Wilcoxon `W` or the
    Kruskal-Wallis `H`), before any correction is applied. Added 2026-09-10, REF-TASK-0055 — it
    is the one field `02-statistical-methodology.md` §3.9's per-hypothesis output needed that
    genuinely belongs on the math result rather than on the report-level wrapper §3.9 now defines
  - `p_value` is uncorrected; `p_value_adjusted` is the value after the family-wise
    correction, and `correction_method` names it. Both are reported: FR-16 requires the
    method and the adjusted values in the Researcher Report, and
    `02-statistical-methodology.md` §3.6 requires the uncorrected value beside it. When the
    family holds one hypothesis, `p_value_adjusted` equals `p_value` and `correction_method`
    is `"none"`
  - `effect_size_measure` names the measure `effect_size` holds: `cliffs_delta` for every
    pairwise comparison, `eta_squared` for a Kruskal-Wallis omnibus, which has no pairwise
    form (§4.1, §3.5)
  - `StatisticalTestResult` is the pure, per-comparison math result. It is not what the
    Researcher Report renders one row of — that is `HypothesisTestSummary`
    (`02-statistical-methodology.md` §3.9), a report-level wrapper the Reporting Engine
    constructs by pairing a `StatisticalTestResult` with the `hypothesis_id` and run counts that
    only Study/ResultAggregate context can supply. This function does not construct that wrapper

**Semantics:**
Applies a specified statistical test to compare algorithms on a single metric.
Two algorithms → Wilcoxon signed-rank test. More than two → Kruskal-Wallis + Holm-Bonferroni
correction (→ 02-statistical-methodology.md §3).

**Preconditions:**
- `experiment.status == "completed"`
- `len(algorithm_ids) ≥ 2`
- `metric_name` is valid in 03-metric-taxonomy/01-index.md
- `test_config.alpha` is in `(0, 1)`

**Postconditions:**
- `conclusion_scope` is `{ problem_instance_ids: list[str], budget: int, study_type: str, notes: list[str] }`. The first three are copied from the Study rather than
  composed, so that a scope statement cannot drift from what was actually run; `notes` carries
  the conditions that are not fields — a diversity shortfall recorded under `CV-021`, a
  non-null `improvement_epsilon`, a Run count below ten (§6.2). It explicitly states which
  problems and conditions are covered —
  prevents over-generalization (MANIFESTO Principle 3)
- `pre_registered` is `true` if this exact comparison appears in `Study.pre_registered_hypotheses`,
  `false` otherwise (exploratory)
- `effect_size` uses Cliff's delta (→ 02-statistical-methodology.md §4)

**Exceptions:**
- `InsufficientRunsError` — fewer than 2 completed Runs per algorithm for this metric

---

### InterpolationStrategy (abstract)

Pluggable strategy for reconstructing `best_so_far` at an evaluation count that was not
directly logged. The Analyzer holds a reference to an `InterpolationStrategy` and delegates
all gap-filling to it.

→ Decision rationale: [adr-003-anytime-curve-interpolation.md](../../02-design/02-architecture/01-adr/adr-003-anytime-curve-interpolation.md)

#### reconstruct(records: list[PerformanceRecord], eval_number: int) → float

**Signature:**
- `records: list[PerformanceRecord]` — sorted ascending by `evaluation_number`; non-empty
- `eval_number: int` — the evaluation count to reconstruct a value for
- returns: `float` — the reconstructed `best_so_far` value at `eval_number`

**Preconditions:**
- `records` is sorted ascending by `evaluation_number`
- `records` is non-empty (at least the eval-1 record exists per ADR-002)
- `eval_number ≥ 1` and `≤ run.budget_used`

**Postconditions:**
- returned value equals `best_so_far` of the most recent record with
  `evaluation_number ≤ eval_number` (Last Observation Carried Forward — the default)

**Default implementation: `LastObservationCarriedForward`**
Returns `records[-1 where evaluation_number ≤ n].best_so_far`.
Carrying `objective_value` forward would propagate the raw result of one evaluation, which
may be worse than the best already seen; `best_so_far` is the quantity the rule was always
about (ADR-023).
This is the **only** implementation permitted without explicit pre-registration in the
Study record (ADR-003).

**Non-default implementations:**
- **There are none in V1, and no Study field declares one.** ADR-003 requires a non-default
  strategy to be declared before execution and locked with the Study; LOCF is the sole V1
  implementation, so `Study` carries no `interpolation_strategy` field and the Analyzer does
  not read one. The abstraction exists for NFR-MODULAR-01, not for a V1 choice.
- A second strategy therefore arrives with a Study field, a schema version bump and an ADR,
  in one change. Adding the field before a second strategy exists would put a parameter with
  methodological consequences into the pre-registration record with exactly one legal value,
  which FR-28 has nothing to say about but which no researcher could act on.
- When one exists it will be labelled in the Report's limitations section (FR-21).
