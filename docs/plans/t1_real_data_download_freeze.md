# T1 Real-Data Download Freeze

Purpose: freeze the Phase 0 download and landing rules for thread `1` before real-data `storm_manifest` QC begins.

This document is an execution aid for `T1-06 / R3 / I{n}`. It does not change any shared schema, CLI contract, artifact path, or ownership boundary.

## Scope

In scope for thread `1`:

- `JTWC Best Track` as the primary label source
- `IBTrACS` as the auxiliary cross-check source
- default year range `2016-2024`, aligned with `configs/data/default.yaml`
- raw-file acquisition, landing, and minimal inventory recording

Out of scope for this phase:

- adding a downloader CLI, crawler, or scheduler
- changing `storm_manifest_v0`
- changing `build_manifest.py`
- changing `ArtifactPaths`
- re-evaluating alternate label sources

## Frozen download targets

### JTWC

- Role: primary label source for `storm_manifest`
- Time range: `2016-2024`
- Landing directory: `data/raw/jtwc/`
- Preferred handling: keep the original source filenames unchanged whenever possible

### IBTrACS

- Role: storm id / season / storm name cross-check support only
- Time range: `2016-2024`
- Landing directory: `data/raw/ibtracs/`
- Supported downstream read formats today: `csv` or `parquet`

## Landing rules

- Keep source filenames unchanged in `data/raw/` whenever possible.
- Preserve the upstream file granularity; do not merge multiple raw files into one ad-hoc local export during Phase 0.
- Nested directories are allowed if the original package layout makes that easier, because the manifest loader already searches recursively.
- Do not rewrite raw files into a new schema just to satisfy the current parser.
- If a package is delivered as an archive, unpack it under the correct raw directory without renaming the inner source files unless unpacking forces a safe suffix fix.

## Minimal acquisition inventory

Each real-data handoff should record the following fields, even if the record stays outside Git:

- `source`: `JTWC` or `IBTrACS`
- `years_requested`
- `years_received`
- `acquired_on`
- `landing_dir`
- `filenames`
- `format`
- `completeness`: `complete`, `partial`, or `blocked`
- `notes`

Recommended handoff template:

```text
source:
years_requested:
years_received:
acquired_on:
landing_dir:
filenames:
format:
completeness:
notes:
```

## Stop conditions

Stop and report a precise blocker instead of forcing Phase 1 onward if any of the following happens:

- the upstream source cannot be accessed
- the requested years cannot be retrieved
- the delivered files cannot be landed under the canonical raw directories
- the delivered files require changing shared schema, CLI shape, or artifact path

## Drift handling

Treat these as `raw_style_drift`, not shared-contract drift by default:

- unexpected delimiters
- preamble or header noise
- encoding differences
- extra upstream columns that can be ignored safely

Treat these as `shared_contract_drift` and escalate to thread `0`:

- new canonical manifest fields appear necessary
- current artifact paths are insufficient
- `build_manifest.py` parameters or exit semantics would need to change

## Phase 0 exit criteria

Phase 0 is complete when all of the following are true:

- the allowed sources, year range, and landing directories are frozen in writing
- filename-preservation and inventory rules are explicit
- thread `1` can start Phase 1 without making new contract decisions
