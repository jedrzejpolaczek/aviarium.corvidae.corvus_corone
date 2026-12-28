# §2.1 Problem Instance

> Index: [docs/03-technical-contracts/01-data-format/01-index.md](01-index.md)

> See GLOSSARY: [Problem Instance](../../GLOSSARY.md#problem-instance)

| Name | Type | Required | Notes |
| --- | --- | --- | --- |
| id | string | yes | Problem Instance UUID (RFC 4122 v4) |
| schema_version | string | yes | Version of the entity schema this record conforms to, e.g. `0.0.3`. Governs the shape of the record, not the identity of the entity. See [13-schema-versioning.md](13-schema-versioning.md) |
| name | string | yes | Human-readable name |
| version | string | yes | Human-readable version for display and citation; never an addressing key (ADR-020). See validation rules |
| provenance | string | yes | Source of this problem (e.g., `real_ml_task`, `synthetic`, `adapted_from_coco`) |
| dimensions | int | yes | Number of hyperparameters in the search space |
| variables | list[`ContinuousVariable` \| `IntegerVariable` \| `CategoricalVariable`] | yes | List of variable descriptors — see the three shapes below. Formalized 2026-09-10, REF-TASK-0067: this row previously described a generic `object` with `bounds` or `choices`, while FR-02's own acceptance criterion already named `ContinuousVariable` with `lower`/`upper` attributes, which no schema here defined |
| dependencies | list[object] | no | Known interactions between variables (e.g., conditional activation); empty list if none |
| objective.type | string | yes | `minimize` or `maximize` |
| objective.noise_level | string | yes | `deterministic` or `stochastic` |
| objective.noise_characterization | string | required if `noise_level == "stochastic"`, else `null` | The noise model, in the form `"<type> σ=<param>"` (e.g. `"gaussian σ=0.1"`, `"uniform σ=0.05"`). This is the field "include characterization in notes" (above) referred to before this field existed — there was no `notes` field to include it in. Added 2026-09-10, REF-TASK-0066, which is also where the parsing grammar into `ProblemInstanceSummary.noise_level`'s `"<type>_<param>"` form is defined (`04-public-api-contract.md`) |
| objective.known_optimum | float | no | Known optimal objective value; `null` if unknown |
| evaluation.budget_type | string | yes | `evaluation_count`, `wall_time`, or `combined` |
| evaluation.default_budget | int or float | yes | Recommended budget for this problem expressed in units of `budget_type` |
| landscape_characteristics | list[string] | no | Known properties of the objective landscape (e.g., `multimodal`, `separable`, `noisy`) |
| real_or_synthetic | string | yes | `real` or `synthetic` |
| domain | string | no | ML or optimization domain this problem represents (e.g., `neural_architecture_search`, `hyperparameter_tuning`) |
| source_reference | string | no | Citation or URL of the paper or system this problem originates from |
| deprecated | bool | yes | `true` once `deprecate_problem()` has been called; `false` on registration. Deprecated entities are excluded from `list_problems()` and still returned by `get_problem()` (ADR-020) |
| deprecation_reason | string | no | Why the entity was deprecated. Required when `deprecated` is `true`, `null` otherwise |
| superseded_by | string | no | UUID of the entity that replaces this one, when there is one. Deprecation without a replacement is legitimate — a problem may simply be withdrawn — so this stays optional even when `deprecated` is `true` |
| created_by | string | yes | Author or system that registered this problem instance |
| created_at | datetime | yes | ISO 8601 UTC timestamp of creation |
| last_updated | datetime | yes | ISO 8601 UTC timestamp of the last write. Under ADR-020 the only write after registration is deprecation, so this equals `created_at` for every entity that has not been deprecated |

**Variable descriptor shapes** (added 2026-09-10, REF-TASK-0067):

| Name | Type | Required | Notes |
| --- | --- | --- | --- |
| name | string | yes | Variable name, unique within `variables` |
| type | string | yes | `"continuous"`, `"integer"`, or `"categorical"` — selects which of the three shapes below applies |

`ContinuousVariable` and `IntegerVariable` additionally carry:

| Name | Type | Required | Notes |
| --- | --- | --- | --- |
| lower | float (continuous) / int (integer) | yes | Inclusive lower bound |
| upper | float (continuous) / int (integer) | yes | Inclusive upper bound |

`CategoricalVariable` additionally carries:

| Name | Type | Required | Notes |
| --- | --- | --- | --- |
| choices | list[any] | yes | The discrete legal values; at least 2 distinct entries |

**Validation rules:**
- `dimensions` must equal `len(variables)`
- For `ContinuousVariable`/`IntegerVariable`, `lower` must be strictly less than `upper`
- For `CategoricalVariable`, `choices` must contain at least 2 distinct values
- `objective.known_optimum` is required if `real_or_synthetic` is `synthetic` (synthetic problems are expected to have a known optimum)
- `objective.noise_characterization` is required, in the form `"<type> σ=<param>"`, if `objective.noise_level == "stochastic"`; `null` if `objective.noise_level == "deterministic"`
- `source_reference` is required if `provenance` is `adapted_from_*` or `real_ml_task`
- `version` is descriptive metadata for display and citation, never an addressing key (ADR-020). Entities are immutable: a revision is a **new** entity with a new UUID, and the old one is deprecated with `superseded_by` pointing at it. There is no field change to version, because there is no field change
- `deprecation_reason` is required when `deprecated` is `true`
- `superseded_by`, when set, must resolve to a Problem Instance, must not be this entity, and must not close a cycle of `superseded_by` links
