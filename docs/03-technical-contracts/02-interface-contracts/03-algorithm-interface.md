# §2 Algorithm Interface

> Index: [01-index.md](01-index.md)

Any class that provides an HPO algorithm MUST implement all methods in this section.
The Algorithm Interface uses the **ask-tell** pattern: the Runner calls `suggest()` to request
candidate solutions, evaluates them via the Problem Interface, then calls `observe()` to feed
results back. All implementations MUST be stateful within a Run and stateless across Runs.

→ Used by: Experiment Runner (§3 — [04-runner-interface.md](04-runner-interface.md))

**Design decisions recorded here:**
- `observe()` is **required** — all algorithms must implement it (no-op is acceptable for
  non-adaptive algorithms; omitting the method causes `F1: Interface not satisfied`, UC-02)
- Search space variable types must be explicitly declared via `get_supported_variable_types()`
  — the Registry validates compatibility before Study execution
- `suggest()` supports batch proposals (`batch_size` parameter) — sequential runners always
  use `batch_size=1`; parallel runners may request larger batches

---

### suggest(context: RunContext, batch_size: int = 1) → list[Solution]

**Signature:**
- `context: RunContext` — `{ remaining_budget: int, elapsed_evaluations: int }`
- `batch_size: int` — number of solutions to propose; must be ≥ 1; default 1
- returns: `list[Solution]` — always a list; length equals `batch_size`

**Semantics:**
Proposes one or more candidate solutions (configurations) to evaluate.
This is the core "ask" step. When `batch_size=1`, the list contains exactly one solution.
Algorithms that do not natively support batching MUST still accept the parameter and
MAY implement it by invoking their single-suggestion logic `batch_size` times.

**Preconditions:**
- `initialize()` has been called before the first `suggest()` call
- `observe()` has been called for all solutions from the previous `suggest()` call
  (except on the very first call)
- `batch_size ≥ 1`

**Postconditions:**
- returned list length equals `batch_size`
- every Solution in the list is within the search space bounds declared during `initialize()`

**Exceptions:**
- `PreconditionViolationError` — if `initialize()` has not been called before the first
  `suggest()` call, or if `observe()` has not been called for all solutions from the previous
  `suggest()` call (ADR-015 extension, REF-TASK-0061)

**Isolation:**
An Algorithm Instance holds state across `suggest`/`observe` cycles within ONE Run.
State MUST NOT persist across Runs (enforced by `initialize()` resetting all internal state).

---

### observe(solution: Solution, result: EvaluationResult) → None

**Signature:**
- `solution: Solution` — the solution that was evaluated
- `result: EvaluationResult` — outcome from `Problem.evaluate()` (→ §1)
- returns: `None`

**Semantics:**
Updates the algorithm's internal model with the outcome of evaluating a solution.
This is the core "tell" step. **Implementation is required.** Non-adaptive algorithms
(e.g., random search) MUST still implement this method; a no-op body satisfies the contract.

**Preconditions:**
- `solution` was returned by the most recent `suggest()` call
- `result` is a valid `EvaluationResult` (→ docs/03-technical-contracts/01-data-format/07-performance-record.md output of Problem.evaluate())

**Exceptions:**
- `PreconditionViolationError` — if `solution` was not returned by the most recent `suggest()`
  call, or `initialize()` has not been called (ADR-015 extension, REF-TASK-0061)

---

### initialize(search_space: SearchSpace, seed: int) → None

**Signature:**
- `search_space: SearchSpace` — the Problem's search space for this Run (→ docs/03-technical-contracts/01-data-format/02-problem-instance.md)
- `seed: int` — run-specific seed injected by the Runner (never generated inside the algorithm)

**Semantics:**
Prepares the algorithm for a new Run on the given search space.
MUST be called once by the Runner before the first `suggest()` call.
MUST reset ALL internal state — no state from prior Runs may persist.

**Preconditions:**
- all variable types in `search_space` are present in `get_supported_variable_types()`
- `seed` is the Runner-assigned seed for this Run (cross-cutting contract §6)

**Postconditions:**
- all internal state is initialized deterministically from `seed`
- subsequent `suggest()`/`observe()` calls are reproducible given the same `seed`
- all state from any prior Run is discarded

**Exceptions:**
- `ValidationError` — if `search_space` declares a variable type not present in
  `get_supported_variable_types()` (ADR-015 extension, REF-TASK-0061)
- `IntegrationError` — if the algorithm implementation depends on an optional external package
  that is not installed (e.g. a missing `nevergrad` dependency; ADR-015 extension,
  REF-TASK-0061)

---

### get_supported_variable_types() → list[str]

**Signature:**
- returns: `list[str]` — subset of `["continuous", "integer", "categorical"]`

**Semantics:**
Declares which search space variable types this algorithm supports.
The Registry validates Problem variable types against this list before allowing the Algorithm
to be paired with a Problem in a Study. An algorithm that declares only `["continuous"]`
MUST NOT be paired with a Problem whose search space contains `integer` or `categorical`
variables; the Registry rejects such pairings with a clear error message.

**Postconditions:**
- returned list is non-empty
- all values are from the set `{"continuous", "integer", "categorical"}`
- result is stable — returns the same list on every call, regardless of Run state

---

### get_parameter_schema() → list[ParameterDescriptor]

> **Added 2026-09-10, REF-TASK-0058.** Gives `03-algorithm-instance.md`'s validation rule "all
> keys in `hyperparameters` must match the algorithm's declared parameter schema" something to
> check against — previously cited by five documents and defined by none.

**Signature:**
- returns: `list[ParameterDescriptor]` — one entry per hyperparameter this Algorithm accepts.
  `ParameterDescriptor` reuses the **same shapes as `SearchSpace` variable descriptors**
  (→ `docs/03-technical-contracts/01-data-format/02-problem-instance.md` §2.1 `variables`:
  `ContinuousVariable`/`IntegerVariable` carry `lower`/`upper`, `CategoricalVariable` carries
  `choices`): `{ name: str, type: "continuous" | "integer" | "categorical" | "fixed", lower: float | int | None, upper: float | int | None, choices: list[any] | None }`.
  `type: "fixed"` is the one addition to the reused vocabulary — a hyperparameter with exactly
  one legal value (e.g. an algorithm that always runs with `popsize` derived from dimension, not
  researcher-set) — and takes neither `lower`/`upper` nor `choices`.

**Semantics:**
Declares the full set of keys `hyperparameters` (→ `03-algorithm-instance.md`) may contain, and
the valid type/range/choices for each, at registration time. The Instance Validator checks every
key in a submitted `hyperparameters` map against this list before registration succeeds
(`ValidationError` if a key is absent from it or a value fails its descriptor — this is bad
input, not an interface-conformance failure, so it is `ValidationError` rather than
`InterfaceViolationError`).

**Postconditions:**
- returned list is stable — same result on every call, independent of Run or registration state
- every `name` is unique within the returned list
- `lower`/`upper` are set only for `"continuous"`/`"integer"` entries, `choices` only for
  `"categorical"`, none of the three for `"fixed"`

**Notes:**
- An algorithm that cannot enumerate a fixed schema ahead of time (e.g. a generic wrapper passing
  arbitrary keyword arguments through to an underlying optimizer it does not itself define,
  such as `NevergradAdapter`) returns `[]`. An empty list means "no declared constraint", not "no
  hyperparameters accepted" — the Instance Validator then admits any keys for that Algorithm, and
  the burden of correctness falls back on `configuration_justification` (already mandatory) rather
  than on structural validation. This is a real loss of a check, documented here rather than
  silently assumed.

---

### get_metadata() → AlgorithmInstance

**Signature:**
- returns: `AlgorithmInstance` — → docs/03-technical-contracts/01-data-format/03-algorithm-instance.md

**Semantics:**
Returns the full Algorithm Instance record for this algorithm, including provenance,
`configuration_justification`, `code_reference`, and `supported_variable_types`.

**Postconditions:**
- `supported_variable_types` in the returned record matches `get_supported_variable_types()`
- `configuration_justification` is non-empty (validated at registration, UC-02 F3)
- `code_reference` is version-pinned (validated at registration, UC-02 F2)
