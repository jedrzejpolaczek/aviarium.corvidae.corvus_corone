# §7 Ecosystem Bridge Interface

> Index: [01-index.md](01-index.md)

> **Added 2026-09-10, REF-TASK-0053.** The Ecosystem Bridge is a V1 container serving UC-06 and
> FR-23..FR-26; this section did not exist, and FR-23 cited it as though it did. Closes the gap
> the Loss Auditor measurement found: the export's signature and return value, the manifest item
> type, which severity blocks an export, how a caller states accepted losses, the override
> mapping `LOSS-COCO-05` refers to, and whether withdrawn items are listed.

The Ecosystem Bridge converts a completed Experiment's data into an external platform's format
(COCO, IOHprofiler, Nevergrad) and reports, before any file is produced, every field or semantic
meaning that conversion could not fully preserve (FR-24, NFR-INTEROP-01). It is separate from
`cc.export_raw_data()` (→ `04-public-api-contract.md`), which exports Corvus's own JSON/CSV
representation and never loses information because it does not translate into a foreign schema.

→ Used by: `cc.preview_export()`, `cc.export()` (→ `04-public-api-contract.md`)

**Design decisions recorded here:**
- **Two calls, not one.** UC-06's flow is explicitly two-step: the system reports the
  information-loss manifest, and only after the Researcher confirms does a file get produced. One
  function computing the manifest and writing the file in the same call would not distinguish
  "the Researcher has not seen the manifest yet" from "the Researcher accepted it" — collapsing a
  decision UC-06 already made into a single, un-interruptible call.
- **Blocking is a per-item property, not a function of severity.** `LOSS-COCO-01` is `critical`
  and does not block an export; `LOSS-COCO-05` is `critical` and does. Both are legitimate: a
  proxy value that degrades analysis quality (`LOSS-COCO-01`) is not the same kind of loss as a
  variable type the target format has no representation for at all (`LOSS-COCO-05`). Each
  `ManifestItem` carries its own `blocks_export: bool`.
- **Withdrawn manifest items need no special handling.** A withdrawn item's `condition` is
  `"never"` by definition (e.g. `LOSS-COCO-09`, withdrawn by ADR-023) — it structurally cannot
  appear in a computed manifest, so there is no "listed but withdrawn" case to design for.

---

## `ManifestItem`

The structured entry type of every Information-Loss Manifest (→ `docs/GLOSSARY.md#information-loss-manifest`).

```
ManifestItem {
  key: str                 # e.g. "LOSS-COCO-01" — matches the manifest key tables in
                            #   01-data-format/11-interoperability-mappings.md §4.x
  severity: str             # "critical" | "warning" | "informational"
  blocks_export: bool       # true only for items §4.x explicitly states block the export
  description: str          # human-readable, matches the corresponding §4.x table row
}
```

`blocks_export` is `true` only where `11-interoperability-mappings.md` explicitly says the export
is blocked (e.g. `LOSS-COCO-05`); every other item, `critical` included, is `false`.

---

### preview_export(experiment_id: str, format: str) → ExportPreview

**Signature:**
- `experiment_id: str` — ID of a completed Experiment
- `format: str` — target ecosystem format: `"coco"`, `"iohprofiler"`, or `"nevergrad"`
- returns: `ExportPreview` — `{ experiment_id: str, format: str, manifest: list[ManifestItem] }`

**Semantics:**
Computes the full information-loss manifest for exporting `experiment_id` to `format` **without
writing any file**. Internally dispatches to the format-specific bridge component (COCO Exporter,
IOH Exporter, or Nevergrad Adapter — the three components already named in the C3 Ecosystem
Bridge diagram) to compute manifest items against the mapping tables in
`01-data-format/11-interoperability-mappings.md` §4.1–§4.3.

**Preconditions:**
- `experiment.status == "completed"`
- `format` is one of the three supported values

**Postconditions:**
- `manifest` is non-empty (NFR-INTEROP-01) — at minimum the `informational` items that always
  apply for the format are present
- no file is written; calling this twice with the same arguments produces the same manifest
  (idempotent) unless the underlying Experiment data changes between calls

**Exceptions:**
- `EntityNotFoundError` — no Experiment with `experiment_id` exists
- `UnsupportedFormatError` — `format` is not one of the three supported values (UC-06 F1)
- `ExperimentNotCompleteError` — `experiment.status != "completed"`

---

### export(experiment_id: str, format: str, overrides: dict[str, Any] | None = None) → ExportResult

**Signature:**
- `experiment_id: str` — ID of a completed Experiment
- `format: str` — target ecosystem format, as `preview_export()`
- `overrides: dict[str, Any] | None` — the losses the caller accepts, keyed by `ManifestItem.key`.
  A key present in `overrides` means the caller has seen and accepted that item; the value is
  `True` for a plain acknowledgement, or an item-specific payload where the item needs actual
  substitute data rather than just acknowledgement. `LOSS-COCO-05` is the one V1 case: its value
  must be a `dict[str, dict[Any, int]]` mapping each categorical variable's name to a
  `{choice: integer_code}` encoding, which is what "resolvable" for a variable type COCO cannot
  represent natively means
- returns: `ExportResult` — `{ experiment_id: str, format: str, path: str, manifest: list[ManifestItem] }`

**Semantics:**
Produces the export file in `format`, after re-computing the same manifest `preview_export()`
would return. A caller is expected to have called `preview_export()` first, reviewed the
manifest, and constructed `overrides` from it — `export()` does not require having called
`preview_export()` in the same session, but does require the same acknowledgement.

**Preconditions:**
- same as `preview_export()`
- every `ManifestItem` in the computed manifest with `blocks_export == true` has its `key`
  present in `overrides`
- `overrides["LOSS-COCO-05"]`, when present, covers every categorical variable in the exported
  Problem Instances — a partial mapping is rejected, not partially applied

**Postconditions:**
- the file at `path` exists and is loadable by the target platform's tooling (`cocopp` for COCO,
  IOHanalyzer for IOHprofiler)
- `manifest` in the return value is identical to what `preview_export()` would return for the
  same arguments, except entries covered by `overrides` are marked resolved rather than blocking
  (`blocks_export` is `false` for them in this return value, even where `preview_export()` would
  have reported `true`)
- a partially written export is never left on disk — the file is written atomically or cleaned up
  on failure (UC-06 postcondition)

**Exceptions:**
- `EntityNotFoundError`, `UnsupportedFormatError`, `ExperimentNotCompleteError` — as
  `preview_export()`
- `ExportValidationError` — a `blocks_export == true` item's `key` is missing from `overrides`, or
  `overrides["LOSS-COCO-05"]` does not cover every categorical variable present (UC-06 F2). The
  message names every unresolved blocking key, not only the first
- `ValidationError` — a mandatory target-format field has no source in the Corvus Corone schema at
  all (e.g. a required numeric field the Experiment's Problem Instances cannot supply under any
  override), distinct from a `blocks_export` item because no override could resolve it (UC-06 F2)

---

## Connects to

- `docs/02-design/01-software-requirement-specification/02-use-cases/07-uc-06.md` — UC-06, the two-step flow this interface implements
- `docs/02-design/01-software-requirement-specification/03-functional-requirements/08-fr-4.7-ecosystem-integration.md` — FR-23..FR-26
- `docs/03-technical-contracts/01-data-format/11-interoperability-mappings.md` — §4.1–§4.3, the manifest key tables `ManifestItem.key`/`severity`/`blocks_export` are read from
- `docs/03-technical-contracts/04-public-api-contract.md` — `cc.preview_export()`, `cc.export()`
- `docs/GLOSSARY.md#information-loss-manifest` — the concept this interface formalizes into `ManifestItem`
