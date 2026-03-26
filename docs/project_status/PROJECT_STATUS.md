# PROJECT_STATUS

Last updated: `2026-03-26`
Overall phase: `Phase A - infrastructure and contracts`
Overall status: `in_progress`
Coordinator: `thread 0`

## 1. Current snapshot

This file is the single shared status board for all threads.
It now also contains the detailed task board for multi-round execution.

Current project state:

- Repository scaffold and module boundaries are in place.
- Repository Git workflow is now documented in `docs/git_strategy.md` with `main` as the only long-lived branch.
- Core configs for data, baselines, model, and evaluation already exist.
- Machine-readable schemas for `storm_manifest_v0`, `sample_index_v0`, and `result_table_v0` are now frozen in code.
- Human-readable contract docs, frozen fixtures, contract tests, and the execution runbook now exist.
- Thin CLI entrypoint skeletons now exist under `scripts/` with shared contract-validation exit semantics.
- A local CPU development environment is now verified on this machine at D:\miniconda\envs\r34_forecast.
- The local Git CLI is now available on this machine at `D:\Git\cmd\git.exe`, with the install rooted at `D:\Git`.
- Local JTWC and IBTrACS raw-data packs are now present under `data/raw/`, and `T1-06 / R3 / I1` has produced a QC-cleared `storm_manifest_v1` freeze candidate under the frozen `storm_manifest_v0` interface.
- The end-to-end runnable pipeline is not finished yet.

Recommended current focus:

1. Resume upstream implementation against the frozen contracts and fixtures.
2. Complete upstream data builders before starting formal training work.
3. Use the thin CLI skeletons for stable entrypoint names and contract-boundary checks, not for thick business logic.
4. Keep all thread updates in this file and the canonical CSV experiment registry.
5. Dispatch new work from the detailed task board below, not from thread names alone.
6. Use the task prompt template plus the runbook, contract docs, and fixtures when assigning work.
7. For repeatable work, keep the same `task_id`, keep the same `round`, and only increase `iteration`.
8. Keep task branches, commit messages, and milestone tags aligned with `task_id / round / iteration / artifact version`.

## 2. Milestone board

| Milestone | Status | Owner thread | Exit criteria | Current note |
| --- | --- | --- | --- | --- |
| A. Infrastructure and contracts | `in_progress` | `0` | Shared schema, paths, config loading, and status rules frozen | Core schemas, contract docs, fixtures, runbook, CSV registry, the local CPU bootstrap on `D:\miniconda`, the local Git CLI on `D:\Git`, and thin CLI entrypoint skeletons are now verified; recurring coordinator refresh remains active |
| B. Label parsing and manifest | `done` | `1` | `storm_manifest_v1` generated with QC notes | JTWC parser baseline, headerless ATCF real-data reader support, ATCF-aware canonical coercion, real-data parser regression coverage, `USA_ATCF_ID`-first IBTrACS cleanup/cross-check, fixture-backed manifest writing, ATCF multi-radii dedupe, stable-storm-id season derivation, duplicate-primary-key validation, and QC notes are now in place; the real-data manifest is freeze-ready under the frozen interface |
| C. Image cube build | `not_started` | `2` | `image_cube_v1` generated with channel stats and QC notes | Crop geometry exists, image ingestion/build pipeline is missing |
| D. Sample index and EDA | `not_started` | `3` | `sample_index_v1` generated with split checks and distribution report | Validation helpers exist, full builder is missing |
| E. Baseline training pipeline | `not_started` | `4` | Frozen data can produce baseline runs and logged results | Persistence and linear trend are present, but training CLI and run pipeline are missing |
| F. Main model and ablation | `blocked` | `5` | Dual-scale temporal model trains on frozen data and exports ablations | Model contract exists, forward pass and training integration are not implemented |
| G. Evaluation and paper outputs | `partial` | `6` | Result tables, grouped metrics, case studies, and paper-ready summaries are reproducible | Core metrics exist, export/report pipeline is not finished |

## 3. Shared artifact status

| Artifact | Latest version | Status | Producer thread | Consumer threads | Notes |
| --- | --- | --- | --- | --- | --- |
| `storm_manifest.parquet` | `storm_manifest_v1` | `done` | `1` | `2, 3, 6` | Fixture-backed parsing, headerless-ATCF real-data parsing, ATCF-aware canonical coercion, `USA_ATCF_ID`-first cross-check reporting, ATCF multi-radii dedupe, stable-storm-id season derivation, and manifest parquet writing now pass validation; a 2026-03-26 real-data smoke now writes a QC-cleared parquet candidate with `9199` rows / `346` storms, `matched=254`, `missing_ibtracs_match=90`, `jtwc_name_conflict=1`, and `name_mismatch=1`; primary key uniqueness and required-field checks pass, and the residual anomalies are documented as accepted risks under the frozen interface |
| `image_cube.zarr` | `unreleased` | `planned` | `2` | `3, 4, 5` | Channel metadata and crop window helpers exist, cube build pipeline is missing |
| `sample_index.parquet` | `unreleased` | `partial` | `3` | `4, 5, 6` | Target naming and split-leak checks exist, full sample builder is missing |
| `experiment_registry.csv` | `v0` | `active` | `0` | `0, 4, 5, 6` | Canonical registry format is now CSV; the Markdown file is explanatory only |
| `result_table.csv` | `unreleased` | `planned` | `6` | `0, 6` | No export pipeline yet |

## 4. Thread board

| Thread | Focus | Status | Completed so far | Current blocker | Next action |
| --- | --- | --- | --- | --- | --- |
| `0` | Coordination and integration | `in_progress` | Architecture docs, frozen schemas, contract docs, runbook, fixtures, CSV experiment registry, local CPU environment docs, local Git setup docs, and thin CLI entrypoint skeletons | No critical blocker; recurring refresh now depends on downstream handoff cadence and drift reports | Maintain `PROJECT_STATUS`, dispatch T1/T2/T3/T4 work against the frozen contracts, and continue `T0-05` updates |
| `1` | Labels and metadata | `done` | JTWC column normalization, required-column checks, IBTrACS crosswalk helper, fixture-backed JTWC parser baseline, headerless ATCF real-data reader support, ATCF-aware canonical coercion, independent parser regression tests, delimiter/error-path plus ATCF/coercion edge-case fixtures, minimal IBTrACS-integrated mismatch reporting with fixture coverage, manifest builder/writer, connected `build_manifest.py` smoke coverage, local real-data inventory under `data/raw/jtwc/` plus `data/raw/ibtracs/`, gated real-data JTWC regression coverage, `USA_ATCF_ID`-first IBTrACS cleanup, generic-name filtering, ATCF multi-radii dedupe, stable-storm-id season derivation, duplicate-primary-key validation, and QC-classified real-data manifest freeze notes | No contract-layer blocker remains; accepted residual data risks are `WP9*` IBTrACS coverage gaps (`missing_ibtracs_match=90`), `WP232020` JTWC name conflict, and `WP232019` cross-source alias mismatch | Handoff the QC-frozen `storm_manifest_v1` candidate to threads `0/2/3/6` and let downstream builders consume the frozen interface |
| `2` | Satellite imagery and crops | `partial` | Himawari channel metadata, frame schedule helper, crop window helper | No reader, aligner, or `image_cube` writer yet | Define raw-image adapter and `image_cube` build path |
| `3` | Sample building and EDA | `partial` | Manifest validation, `r34_mean` helper, target column naming, split leakage check | No full sample assembly logic and no EDA outputs yet | Consume the frozen `storm_manifest_v1` candidate and implement the sample index builder |
| `4` | Training framework and baselines | `partial` | YAML loader, persistence baseline, linear-trend baseline, verified local CPU environment on `D:\miniconda\envs\r34_forecast`, and thin `train_baseline.py` CLI contract validation | Runnable baseline execution and result export are still pending | Wire the real baseline pipeline into the thin CLI once `sample_index_v0` is available |
| `5` | Main model and ablations | `blocked` | Model spec dataclasses and config file | No training skeleton, no forward pass, and no frozen `sample_index` yet | Wait for frozen `sample_index` and baseline pipeline, then implement model core |
| `6` | Evaluation and paper support | `partial` | Core metrics, grouped evaluation helper, and thin `evaluate_run.py` CLI contract validation | No grouped export writer, case-study pipeline, or paper-summary generator yet | Add result formatting/export once baseline runs are available |

## 5. Cross-thread blockers

| Blocker | Impact | Owner | Resolution target |
| --- | --- | --- | --- |
| Main model contract is ahead of data/training readiness | Thread `5` would otherwise churn on unstable interfaces | `0, 5` | Delay formal model work until data and baseline interfaces are frozen |
| `image_cube` is still frozen only at the metadata-example level | Thread `2` still needs to turn the contract into a real builder without changing downstream interfaces | `0, 2` | Implement thread `2` against the documented metadata surface and raise drift if the contract is insufficient |

## 6. Update rules

Every thread update must include:

- `task_id/round/iteration`: which task family and which iteration this update belongs to
- `status`: only `done`, `partial`, or `blocked`
- `artifact/version`: what changed in this iteration
- `what changed`: short summary of net-new work
- `verification`: what was checked in this iteration
- `current blocker`: if any
- `next action`: the next concrete handoff or task

Update cadence:

- Start of day: coordinator sets priority for active threads
- End of day: each active thread updates its row in this file
- End of week: coordinator freezes milestone notes and syncs `experiment_registry.csv`
- End of each iteration: the owner records what was learned and whether another iteration is required

## 6A. Plan drift and architecture change rules

Use this section whenever implementation reality starts to diverge from the original plan,
project architecture, or previously dispatched task prompts.

Decision priority:

1. Frozen artifacts, validated code, and passing tests take priority over outdated planning text.
2. Shared contract changes must never be applied silently.
3. `PROJECT_STATUS.md` is the current operational truth, but it must stay aligned with code and accepted docs.

Drift categories:

- `minor_drift`: implementation detail changed, but shared interfaces and artifact semantics did not change
- `shared_contract_drift`: schema, split, metric, CLI, artifact path, or handoff contract changed
- `major_design_change`: milestone boundary, module ownership, or end-to-end workflow changed

Required handling:

- For `minor_drift`, update the relevant task iteration notes in this file and continue work.
- For `shared_contract_drift`, pause affected downstream tasks, escalate to thread `0`, and update code contracts, tests, docs, and task prompts in the same iteration before resuming parallel work.
- For `major_design_change`, treat it as a formal design-change round owned by thread `0`; update architecture docs, status board, task prompts, and milestone notes before dispatching new work.

Change control rules:

- Do not preserve an obsolete plan by forcing code into a known-wrong interface.
- Do not treat unverified experimental code as the new canonical design.
- When a shared contract changes, version the artifact or interface explicitly instead of silently reusing the old name.
- Every accepted drift decision must state which source is now canonical: code contract, test, artifact spec, or architecture doc.

## 6B. Repository workflow rules

- `main` is the only long-lived branch. Do not add long-lived `develop`, `release`, or experiment branches.
- Each task iteration should normally map to one short branch named like `feat/T4-01-R1-I1-baseline-cli`.
- Allowed prefixes are `feat`, `fix`, `docs`, `refactor`, `chore`, and `spike`.
- Rebase onto the latest `main` before merge and keep `main` history linear.
- Treat shared semantic changes across `src/r34_forecast/data/contracts.py`, `tests/fixtures/`, `docs/contracts/`, and `docs/project_status/PROJECT_STATUS.md` as one coordinated change set.
- Frozen runs belong in `experiments/experiment_registry.csv`; Git branches are not the experiment registry.
- Detailed repository rules live in `docs/git_strategy.md`.

Minimum drift record:

- `change type`
- `what conflicted`
- `decision`
- `affected threads`
- `required follow-up`
- `resume condition`

Resume rule:

- Affected downstream tasks may resume only after thread `0` confirms that code, tests, `PROJECT_STATUS.md`, and the relevant task prompts are consistent again.

## 6B. Accepted drift decisions

| Date | Change type | What conflicted | Decision | Canonical source | Affected threads | Resume condition |
| --- | --- | --- | --- | --- | --- | --- |
| `2026-03-25` | `shared_contract_drift` | `src/r34_forecast/utils/registry.py` already wrote CSV while the documented registry lived in `experiment_registry.md` | Freeze the canonical experiment registry as `experiments/experiment_registry.csv`; keep the Markdown file explanatory only | `src/r34_forecast/utils/registry.py`, `experiments/experiment_registry.csv` | `0, 4, 5, 6` | All registry readers and prompts reference the CSV path |
| `2026-03-25` | `shared_contract_drift` | Shared artifact contracts were described in multiple docs without one machine-readable source | Freeze `storm_manifest_v0`, `sample_index_v0`, and `result_table_v0` in `src/r34_forecast/data/contracts.py`, then mirror them in `docs/contracts/` and `tests/fixtures/` | `src/r34_forecast/data/contracts.py`, `docs/contracts/`, `tests/fixtures/` | `0, 1, 3, 4, 5, 6` | Downstream tasks use the code schema, matching docs, and frozen fixtures together |
| `2026-03-26` | `shared_contract_drift` | Older planning text still used `train_model` while the frozen CLI contract and task prompts used `train_main_model` | Freeze `train_main_model` as the canonical main-model entrypoint and align scripts/docs to that name | `scripts/README.md`, `docs/project_status/PROJECT_STATUS.md`, `docs/plans/r34_forecast_engineering_implementation_plan.md` | `0, 4, 5, 6` | CLI docs, status, and prompts all reference `train_main_model` |
| `2026-03-26` | `minor_drift` | T1 status text assumed the real-data packs were missing, but local JTWC and IBTrACS raw files are now present and the verified blocker is parser/crosswalk compatibility | Reopen thread `1` as `T1-01 / R1 / I2` through `T1-05 / R2 / I2` for real-data compatibility while keeping the frozen schema, artifact path, and CLI contract unchanged | `docs/project_status/PROJECT_STATUS.md`, verified smoke results from `scripts/build_manifest.py` against `data/raw/jtwc/` and `data/raw/ibtracs/` | `0, 1, 2, 3, 6` | `T1-01 / R1 / I2` is dispatched, downstream consumers wait for a first real-data manifest candidate, and `T1-06 / R3 / I1` stays blocked until QC inputs exist |
| `2026-03-26` | `minor_drift` | The real IBTrACS WP CSV includes a non-data units row and JTWC `WPNNYYYY` ids align with `USA_ATCF_ID`, not `SID` | Filter non-data season rows, keep `SID` for provenance, and use `USA_ATCF_ID` as the primary real-data cross-check key while leaving the report schema unchanged | `src/r34_forecast/data/labels/ibtracs.py`, `tests/test_ibtracs_crosscheck.py`, `docs/project_status/PROJECT_STATUS.md`, and real-data smoke via `scripts/build_manifest.py` | `0, 1, 2, 3, 6` | `PROJECT_STATUS.md`, `T1_TASK_PROMPTS.md`, and downstream handoff notes all describe `USA_ATCF_ID`-first real-data matching |
| `2026-03-26` | `minor_drift` | Real JTWC ATCF files carry multiple wind-radius rows per `storm_id/time`, cross-year storms need a stable season source, and IBTrACS `track_type` can create false ambiguous matches in the real-data smoke | Keep only `34 kt` rows or all-zero placeholders for manifest inputs, derive `season` from the stable `storm_id` year, prefer `track_type=main` when present, and keep the frozen schema, artifact path, and CLI contract unchanged while classifying the remaining `WP9*` / name anomalies as accepted data risks | `src/r34_forecast/data/labels/jtwc.py`, `src/r34_forecast/data/labels/ibtracs.py`, `src/r34_forecast/data/build_dataset/manifest.py`, `tests/`, `docs/project_status/PROJECT_STATUS.md`, and verified real-data smoke via `scripts/build_manifest.py` | `0, 1, 2, 3, 6` | Downstream threads consume the QC-frozen manifest under the existing interface, and accepted residual anomalies remain documented as data-level risks rather than contract drift |

## 7. Thread update template

```text
[thread_id]
task_id:
round:
iteration:
status:
artifact/version:
what changed:
verification:
current blocker:
next action:
```

## 8. Detailed task board

Use this section for task-sized dispatch, not thread-sized summaries.

Rules:

- One task card should own one concrete output.
- One task card should have one primary writable scope.
- One task card should have a clear dependency boundary.
- Reuse one `task_id` for the same long-lived task family.
- Use `round` to represent dependency stage such as `R1`, `R2`, `R3`.
- Use `iteration` to represent repeated work within the same task family and same round, such as `I1`, `I2`, `I3`.
- Example: `T4-05 / R3 / I2` means the second optimization iteration of the single-frame CNN task in round 3.
- After each iteration, update both the detailed task board and the thread board above.

Task status values:

- `todo`
- `in_progress`
- `blocked`
- `done`

## 9. Current priority queue

| Priority | Task ID | Thread | Round | Iteration | Status | Goal |
| --- | --- | --- | --- | --- | --- | --- |
| `P0` | `T0-04` | `0` | `R1` | `I1` | `done` | Ship thin CLI entrypoint skeletons with shared contract-validation semantics |
| `P0` | `T0-05` | `0` | `R1` | `I1` | `done` | Refresh blockers, drift notes, and handoff guidance after the CLI skeleton landing |
| `P1` | `T1-01` | `1` | `R1` | `I2` | `done` | Stabilize the JTWC raw-file reader against headerless real-data ATCF `.dat` files while preserving the fixture path |
| `P1` | `T1-02` | `1` | `R1` | `I2` | `done` | Extend canonical coercion to real JTWC time, lat/lon, storm ID, and storm-name encodings after the parser baseline is accepted |
| `P1` | `T1-03` | `1` | `R1` | `I2` | `done` | Add real-data regression tests and edge-case fixtures without reopening the frozen schema |
| `P1` | `T1-04` | `1` | `R2` | `I2` | `done` | Validate real-data IBTrACS cross-check semantics, prioritizing `USA_ATCF_ID` alignment without changing the report schema |
| `P1` | `T1-05` | `1` | `R2` | `I2` | `done` | Rebuild the manifest writer path on top of the accepted real-data parser/cross-check baseline and produce a first real-data candidate |
| `P1` | `T1-06` | `1` | `R3` | `I1` | `done` | Run real-data manifest QC, classify residual anomalies as accepted risks, and promote the frozen `storm_manifest_v1` candidate |
| `P1` | `T2-01` | `2` | `R1` | `I1` | `todo` | Define raw Himawari adapter and input file contract |
| `P1` | `T3-01` | `3` | `R1` | `I1` | `todo` | Draft sample-index builder around frozen field names |
| `P1` | `T4-01` | `4` | `R1` | `I1` | `in_progress` | Restore config-loading environment and baseline run contract |
| `P2` | `T6-01` | `6` | `R1` | `I1` | `todo` | Define result export schema for baseline and model runs |

## 10. Round-based and iterative task families

Any task family can repeat as `I{n}` before it is accepted. When a task needs repeated tuning,
bug fixing, integration repair, or performance work under the same dependency stage, keep the same
`task_id` and `round`, and only increment the `iteration`.

Known iterative families:

- `T4-03 / R2 / I{n}`: baseline run pipeline often needs several integration and smoke-test passes.
- `T4-05 / R3 / I{n}`: single-frame CNN baseline is expected to iterate on model shape, training stability, and export compatibility.
- `T5-02 / R1 / I{n}` and `T5-03 / R2 / I{n}`: main-model forward path and training integration usually need multiple stabilization loops.
- `T6-02 / R1 / I{n}` and `T6-04 / R3 / I{n}`: result export often iterates with upstream run outputs.

### Thread 0: coordination and integration

- `T0-01 / R1`: freeze canonical `storm_manifest` fields and required columns in code and docs.
- `T0-02 / R1`: freeze canonical `sample_index` fields, target names, and split rules.
- `T0-03 / R1`: add contract tests for manifest, sample index, metrics, and paths.
- `T0-04 / R1`: define and ship thin CLI skeletons for build, train, and eval entrypoints.
- `T0-05 / Rn / I{n}`: refresh blockers, versions, and handoff notes every iteration.

### Thread 1: labels and metadata

- `T1-01 / R1 / I{n}`: implement and stabilize the JTWC raw-file reader and normalized DataFrame loader.
- `T1-02 / R1 / I{n}`: parse time, lat/lon, `vmax`, and quadrant `R34` values into canonical dtypes.
- `T1-03 / R1 / I{n}`: add and refine tests for normalization, missing fields, and parser edge cases.
- `T1-04 / R2 / I{n}`: join IBTrACS cross-checks and compute manifest-ready fields.
- `T1-05 / R2 / I{n}`: write `storm_manifest_v0` and iterate on QC notes until handoff is stable.
- `T1-06 / R3 / I{n}`: resolve anomalies and promote frozen `storm_manifest_v1`.

### Thread 2: satellite imagery and crops

- `T2-01 / R1 / I{n}`: define and refine the raw Himawari adapter, channel naming, and required metadata.
- `T2-02 / R1 / I{n}`: implement and stabilize frame scheduling and file-resolution logic.
- `T2-03 / R2 / I{n}`: implement dual-scale crop extraction around storm centers.
- `T2-04 / R2 / I{n}`: write `image_cube_v0` with metadata and channel stats, then refine integration issues.
- `T2-05 / R3 / I{n}`: run image QC and promote frozen `image_cube_v1`.

### Thread 3: sample building and EDA

- `T3-01 / R1 / I{n}`: implement and refine the sample-index builder skeleton around frozen target names and split rules.
- `T3-02 / R1 / I{n}`: add split assignment, leakage checks, and missing-sample rejection logic.
- `T3-03 / R2 / I{n}`: build `sample_index_v0` from `storm_manifest_v0` and `image_cube_v0`.
- `T3-04 / R2 / I{n}`: produce and refine EDA summary and split leak report.
- `T3-05 / R3 / I{n}`: resolve sample anomalies and promote frozen `sample_index_v1`.

### Thread 4: training framework and baselines

- `T4-01 / R1 / I{n}`: restore a reproducible config-loading environment and validate baseline configs.
- `T4-02 / R1 / I{n}`: define and refine the baseline run contract: inputs, outputs, metrics, and artifact layout.
- `T4-03 / R2 / I{n}`: implement and stabilize runnable persistence and linear-trend entrypoints on `sample_index_v0`.
- `T4-04 / R2 / I{n}`: add baseline smoke tests and registry update flow until baseline handoff is stable.
- `T4-05 / R3 / I{n}`: add and iteratively improve single-frame CNN as the first trainable image baseline until acceptance criteria are met.

### Thread 5: main model and ablations

- `T5-01 / R0 / I{n}`: freeze and refine the batch I/O contract for the main model before implementation.
- `T5-02 / R1 / I{n}`: implement and stabilize the dual-scale temporal forward path against the frozen batch contract.
- `T5-03 / R2 / I{n}`: add training integration, checkpoints, and ablation config variants through repeated stabilization passes.
- `T5-04 / R3 / I{n}`: add multi-task `VMAX` and uncertainty heads after the base model stabilizes.

### Thread 6: evaluation and paper support

- `T6-01 / R1 / I{n}`: freeze and refine the result export schema for run-level and grouped outputs.
- `T6-02 / R1 / I{n}`: implement and refine export of `result_table` and grouped metrics from baseline outputs.
- `T6-03 / R2 / I{n}`: add case-study selection rules and an event summary template.
- `T6-04 / R3 / I{n}`: extend and refine the export path to main-model runs and ablations.

## 11. Recurring multi-round tasks

| Task ID | Owner | Frequency | Goal |
| --- | --- | --- | --- |
| `R-STATUS` | `0` | every active round | Refresh `PROJECT_STATUS.md` and mark newly blocked tasks |
| `R-REGISTRY` | `0, 4, 5, 6` | every frozen run | Register each frozen run in `experiment_registry.csv` |
| `R-QA` | `0` | before merging interface changes | Run contract and smoke tests |
| `R-HANDOFF` | `all` | end of each task round | Record output path, version, blocker, and next consumer |
| `R-ITER` | `all` | after each iteration | Record what was learned, what remains unstable, and whether the next iteration should keep the same scope or narrow it |

## 12. Dispatch template

When assigning a task to any thread, use [TASK_PROMPT_TEMPLATE.md](./TASK_PROMPT_TEMPLATE.md)
to ensure the prompt always includes `task_id`, `round`, `iteration`, goal, context docs,
context code, write scope, forbidden scope, deliverables, done criteria, verification,
and the handoff format.


