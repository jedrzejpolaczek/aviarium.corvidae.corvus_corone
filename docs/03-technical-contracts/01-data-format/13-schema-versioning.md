# §6 Schema Versioning

> Index: [01-index.md](01-index.md)

This section defines how the data format schema is versioned, what changes require a version bump,
how the version identifier is stored, and how artifacts produced under older schemas are handled.
The full governance policy (notice periods, deprecation authority, long-term storage) is in
[`docs/05-community/02-versioning-governance.md`](../../05-community/02-versioning-governance.md).

---

## 6.1 Version Identifier Format

Schema versions follow **semantic versioning** `MAJOR.MINOR.PATCH`:

| Component | When to increment | Examples |
|---|---|---|
| `MAJOR` | A **breaking change** — any stored artifact from the previous version will fail validation under the new schema | `1.0.0` → `2.0.0` |
| `MINOR` | A **non-breaking addition** — new optional fields or new entity types; old artifacts remain valid | `1.0.0` → `1.1.0` |
| `PATCH` | A **correction** — typo fixes, clarifying text, no structural change | `1.0.0` → `1.0.1` |

The current schema version is declared at the top of [`01-index.md`](01-index.md).
It is `0.0.4` and stays below `1.0.0` until the V1 release, so pre-release schema changes are
not breaking changes and do not owe a migration guide.

---

## 6.2 Breaking vs. Non-Breaking Changes

### Breaking changes (increment MAJOR)

The following mutations to any entity schema are **always breaking**:

- Removing a field that was previously required
- Renaming a field (equivalent to remove + add)
- Changing the type of an existing field (e.g., `string` → `list[string]`)
- Changing a validation constraint in a way that rejects previously valid values
  (e.g., tightening the `version` regex, making an optional field required)

A breaking change requires:
1. A MAJOR version bump
2. An Architecture Decision Record documenting the reason
3. A migration guide for existing artifacts (see §6.4)
4. A deprecation notice for the previous MAJOR version
   (see [`02-versioning-governance.md`](../../05-community/02-versioning-governance.md) §3)

### Non-breaking changes (increment MINOR)

- Adding a new **optional** field to an existing entity
- Adding a new entity type
- Relaxing a validation constraint so that previously invalid values become valid

Old artifacts remain fully valid under the new MINOR version; no migration is needed.

### Corrections (increment PATCH)

- Fixing typos or formatting in field descriptions
- Clarifying a definition without changing its meaning
- No structural or validation changes

---

## 6.3 The `schema_version` Field

Every entity record listed below **must** include a `schema_version` field recording the schema
version under which it was created. The field is declared in each entity schema in this
directory, which together with cross-entity rules `CV-001`..`CV-024` is where the provenance
chain is enforced:

```
Problem Instance record:    schema_version
Algorithm Instance record:  schema_version
Study record:               schema_version
Experiment record:          schema_version  (+ runner_version, platform details)
Run record:                 schema_version
Performance Record:         schema_version
ResultAggregate:            schema_version
Report:                     schema_version
```

**Performance Record carries its own field** (decided 2026-09-10, REF-TASK-0057) rather than
inheriting from its Run or being versioned only through the file format — see
[07-performance-record.md](07-performance-record.md) and the cost analysis in
[10-file-formats.md](10-file-formats.md) §3.3.

The full reproducibility provenance tuple stored in an Experiment record is:

```
(problem_version, algorithm_version, schema_version, runner_version)
```

This tuple is the artifact the reproducibility guarantee rests on
(MANIFESTO Principles 19–21). Given an Experiment ID, the system must be able to
enumerate all artifact versions involved and confirm they are still available.

---

## 6.4 Handling Artifacts Created Under Older Schemas

When the system reads an artifact whose `schema_version` differs from the current schema version:

| Situation | Handling |
|---|---|
| `PATCH` difference only | Accept without modification. |
| `MINOR` difference (artifact is older) | Accept; new optional fields are absent — treat as `null` or default. |
| `MINOR` difference (artifact is newer) | Reject with a clear error: `SchemaVersionError: artifact schema X.Y.Z is newer than supported X.Y'.Z'` |
| `MAJOR` difference | Reject with a clear error: `SchemaVersionError: artifact schema MAJOR.y.z is incompatible with current MAJOR'.y'.z'`. A migration script must be applied first. |

**Migration scripts**, when required, are stored under `tools/migrations/` and named
`migrate_vX_to_vY.py`. Each script converts a stored artifact from MAJOR version X to
MAJOR version Y and updates the `schema_version` field. Running a migration is an
explicit, operator-initiated action — the system never silently mutates stored data.

---

## 6.5 Where Schemas Are Stored and Versioned

- **Canonical definition:** this document tree (`docs/03-technical-contracts/01-data-format/`)
- **Machine-readable schemas:** `schemas/` directory at the repository root, named
  `entity-name.v{MAJOR}.{MINOR}.schema.json` (e.g., `problem-instance.v1.0.schema.json`)
- **Versioned alongside code:** schema files are committed to the same repository as the
  library code. A schema MAJOR version bump is always accompanied by a library MAJOR version bump.
- **No separate schema registry** is used in V1. The repository is the registry.

> **`TODO: REF-TASK-0005`** — Decide whether a separate machine-readable schema registry
> (e.g., JSON Schema files under `schemas/`) is needed for V1, or whether the narrative
> tables in this document tree are sufficient. Owner: technical lead.
> Acceptance: decision documented in an ADR.
