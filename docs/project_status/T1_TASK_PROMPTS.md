# T1 Task Prompts

Last updated: `2026-03-26`
Purpose: `ready-to-dispatch prompts for thread 1 label and manifest tasks`
Template source: [TASK_PROMPT_TEMPLATE.md](./TASK_PROMPT_TEMPLATE.md)

## Usage note

- The prompts below are the original `I1` dispatch prompts. Do not reuse their older assumptions about empty raw-data directories without checking [PROJECT_STATUS.md](./PROJECT_STATUS.md).
- As of `2026-03-26`, local real-data packs exist under `data/raw/jtwc/` and `data/raw/ibtracs/`, and a real-data smoke through `scripts/build_manifest.py` now succeeds after the headerless-JTWC fixes plus `USA_ATCF_ID`-first IBTrACS cleanup.
- The accepted recovery sequence `T1-01 / R1 / I2` -> `T1-02 / R1 / I2` -> `T1-03 / R1 / I2` -> `T1-04 / R2 / I2` -> `T1-05 / R2 / I2` -> `T1-06 / R3 / I1` is complete; there is no active thread-1 dispatch pending under the frozen interface.
- Do not redispatch `T1-01` through `T1-06` unless a regression breaks primary key uniqueness, required-field checks, the accepted QC classification, or thread `0` records a new drift decision.
- `T1-06` now concludes with a QC-frozen real-data manifest candidate and anomaly counts `matched=254`, `missing_ibtracs_match=90`, `jtwc_name_conflict=1`, and `name_mismatch=1`; the accepted residual risks are all `WP9*` IBTrACS coverage gaps, `WP232020` JTWC internal name conflict, and `WP232019` JTWC/IBTrACS alias mismatch.
- In these `I2` recovery passes, keep the frozen schema, artifact path, and CLI contract unchanged; the work is real-data compatibility and QC, not a contract redesign.
- All prompts below follow the drift rules in [PROJECT_STATUS.md](./PROJECT_STATUS.md); if a task discovers `schema / split / metrics / CLI / artifact path` drift, stop at the contract boundary and route the decision back through thread `0`.
- Every prompt below explicitly grounds on `docs/llm_execution_runbook.md`, [storm_manifest_v0.md](../contracts/storm_manifest_v0.md), and concrete fixtures under `tests/fixtures/`.
- Verification commands should use `& 'D:\miniconda\envs\r34_forecast\python.exe' ...`; do not rely on the current shell default `python`.
- Keep source filenames unchanged in `data/raw/` whenever possible. Do not change the frozen manifest schema just to accommodate a raw-data quirk.

## T1-01 / R1 / I1

```text
你是线程 1。

本轮任务：T1-01 / R1 / I1
建议分支：codex/feat/T1-01-R1-I1-jtwc-reader
任务类型：执行

目标：
实现 `parse_best_track_table()` 的第一版 JTWC 原始文件读取与规范化加载器，先打通 frozen fixture，再为真实 JTWC 变体保留清晰扩展点。

任务背景：
当前仓库已经冻结了 `storm_manifest_v0` 的上游 canonical 列名，但 `src/r34_forecast/data/labels/jtwc.py` 中的 `parse_best_track_table()` 仍然是 stub。
当前 `data/raw/jtwc/` 目录为空，因此本轮需要先用 `tests/fixtures/jtwc_minimal_raw.txt` 打通 parser contract，同时避免把实现写成“只能吃这一种样式”的一次性脚本。
后续真实 JTWC 文件很可能在分隔符、表头、前置说明行或编码细节上有变化；优先在 reader 内部增加输入探测和失败提示，不要改动 canonical 列名或 manifest schema。

漂移假设：
- 本任务假设 `storm_manifest_v0` 共享契约已经冻结，默认不应修改 schema。
- 本任务可能发现的是“原始 JTWC 文件样式漂移”，不是共享 contract drift。
- 如果兼容真实样式必须新增 canonical 列、修改 artifact path 或变更 CLI contract，立刻停在 contract boundary 并回传给线程 `0`。

上下文文档：
- docs/project_status/PROJECT_STATUS.md
- docs/llm_execution_runbook.md
- docs/contracts/storm_manifest_v0.md
- tests/fixtures/README.md

上下文夹具：
- tests/fixtures/jtwc_minimal_raw.txt
- tests/fixtures/storm_manifest_v0_expected.csv

上下文代码：
- src/r34_forecast/data/labels/jtwc.py
- src/r34_forecast/data/labels/__init__.py
- tests/test_fixture_consistency.py

允许修改范围：
- src/r34_forecast/data/labels/jtwc.py
- src/r34_forecast/data/labels/__init__.py
- tests/

禁止修改：
- 不要修改 `src/r34_forecast/data/contracts.py` 或 `docs/contracts/storm_manifest_v0.md`
- 不要补写 manifest builder、sample-index builder、训练或评估逻辑
- 不要顺手修改未授权的共享 schema、split 规则、指标定义

输入：
- 当前 `JTWC_REQUIRED_COLUMNS`、`standardize_jtwc_columns()`、`require_jtwc_columns()` 的约定
- `tests/fixtures/jtwc_minimal_raw.txt` 的最小输入形态
- 后续会落到 `data/raw/jtwc/` 的真实 JTWC 文件，但本次不要因为缺少真实样本而推迟 parser 边界落地

输出物：
- 可工作的 `parse_best_track_table()`
- 最小 parser smoke tests 或等价验证代码
- 明确的 unsupported-format 错误路径，供后续真实样式迭代使用

完成标准：
- `parse_best_track_table()` 能读取最小夹具并返回 canonical 列名的 DataFrame
- parser 内部对 header/delimiter/前置噪声的处理留有可扩展分支，而不是把 fixture 解析写死为一次性逻辑
- 无法识别的输入会给出可定位错误，而不是静默吞掉问题
- 产物可被下一线程直接消费

验证要求：
- 至少新增并运行针对 `parse_best_track_table()` 的测试，命令使用 `& 'D:\miniconda\envs\r34_forecast\python.exe' -m pytest -q`
- 证明 parser 输出通过 `require_jtwc_columns()` 校验，并能与 `storm_manifest_v0_expected.csv` 的上游列集合对齐

停止条件：
- 如果完成标准达成，则结束当前任务族本次迭代
- 如果真实 JTWC 样式要求改变 canonical 列、artifact path 或 CLI contract，立即停在共享契约边界并记录 drift
- 如果未达成但方向正确，则回传建议的下一次 `iteration`

协作要求：
- 优先把复杂性留在 `src/r34_forecast/data/labels/`，不要把业务逻辑塞进脚本层
- 如果需要为真实数据变体预留 helper，可以新增小型私有函数，但不要重构不相关模块
- 回传时说明 fixture 已覆盖什么、真实数据仍缺什么

完成后请严格按下面格式回传：

[1]
task_id:
round:
iteration:
status:
artifact/version:
what changed:
verification:
current blocker:
recommended next iteration:
handoff to:
next action:
```

## T1-02 / R1 / I1

```text
你是线程 1。

本轮任务：T1-02 / R1 / I1
建议分支：codex/feat/T1-02-R1-I1-jtwc-dtypes
任务类型：执行

目标：
把 JTWC 解析结果中的 `time`、`lat`、`lon`、`vmax`、四象限 `R34` 和 `storm_id` 统一到 downstream 可直接消费的 canonical 语义与 dtype。

任务背景：
`storm_manifest_v0` 已经冻结了字段名和目标 dtype，但线程 `1` 目前只停留在列名标准化和 required-column 检查层面。
本任务默认建立在 `T1-01 / R1 / I1` 已经验收的前提上；如果 parser 基线尚未稳定，不要并行展开本任务。
如果本轮不把时间、数值和 storm id 语义先收紧，后续 manifest builder、IBTrACS cross-check 和 sample builder 会在 join key、时区和数值异常处理上产生隐式分歧。
本任务只负责把 parser 输出收敛到 canonical 语义，不负责补 `season`、`basin`、`source`、`r34_mean` 这类 manifest 组装字段。

漂移假设：
- 本任务假设 `storm_manifest_v0` 的字段集合和含义已经冻结。
- 本任务可能发现的是原始值清洗规则不足，例如坏时间、坏数值或 storm id 噪声，而不是共享 schema 漂移。
- 如果任何清洗需求会迫使你修改 frozen 字段定义、artifact path 或 CLI contract，停在 contract boundary 并交回线程 `0`。

上下文文档：
- docs/project_status/PROJECT_STATUS.md
- docs/llm_execution_runbook.md
- docs/contracts/storm_manifest_v0.md
- tests/fixtures/README.md

上下文夹具：
- tests/fixtures/jtwc_minimal_raw.txt
- tests/fixtures/storm_manifest_v0_expected.csv

上下文代码：
- src/r34_forecast/data/labels/jtwc.py
- src/r34_forecast/data/labels/ibtracs.py
- src/r34_forecast/data/build_dataset/manifest.py

允许修改范围：
- src/r34_forecast/data/labels/jtwc.py
- tests/

禁止修改：
- 不要在本任务里写 manifest parquet、CLI glue 或 sample-index 逻辑
- 不要改动 `src/r34_forecast/data/contracts.py`、`docs/contracts/` 或 split/metrics 规则
- 不要顺手修改未授权的共享 schema、split 规则、指标定义

输入：
- `T1-01` 产出的 parser 输出和失败模式
- `storm_manifest_v0` 对 `time`、`lat`、`lon`、`vmax`、`r34_*` 的 dtype 约定
- `normalize_storm_id()` 的现有 join-key 语义

输出物：
- 可复用的 canonical coercion 逻辑
- 覆盖时间、数值和 storm id 规范化的测试

完成标准：
- parser 输出中的 `time` 被统一为 UTC 语义，`storm_id` 可稳定用于后续 cross-check
- `lat`、`lon`、`vmax`、`r34_*` 的清洗规则明确，坏值会被定位而不是静默传播
- 本任务不引入 manifest-only 字段，也不改变 canonical 列集合
- 产物可被下一线程直接消费

验证要求：
- 运行与 dtype/coercion 相关的测试，命令使用 `& 'D:\miniconda\envs\r34_forecast\python.exe' -m pytest -q`
- 证明经过 coercion 的 fixture 行能与 `storm_manifest_v0_expected.csv` 中对应的原始字段语义一致

停止条件：
- 如果完成标准达成，则结束当前任务族本次迭代
- 如果清洗规则需要修改 frozen 字段定义或交叉线程接口，立即停在共享契约边界并记录 drift
- 如果未达成但方向正确，则回传建议的下一次 `iteration`

协作要求：
- 让 coercion 逻辑尽量靠近 parser，避免把值清洗分散到多个下游模块
- 如果发现原始值异常，优先给出可复现错误和最小定位信息
- 回传时区分“当前已冻结的 canonical 语义”和“真实数据待验证的边角规则”

完成后请严格按下面格式回传：

[1]
task_id:
round:
iteration:
status:
artifact/version:
what changed:
verification:
current blocker:
recommended next iteration:
handoff to:
next action:
```

## T1-03 / R1 / I1

```text
你是线程 1。

本轮任务：T1-03 / R1 / I1
建议分支：codex/feat/T1-03-R1-I1-parser-tests
任务类型：执行

目标：
为 JTWC 规范化链路补齐独立测试，覆盖列标准化、缺列、解析失败、dtype coercion 和 parser edge cases，形成线程 `1` 的回归保护层。

任务背景：
当前仓库只有 `tests/test_fixture_consistency.py` 在间接覆盖最小输入到 manifest fixture 的映射，尚未把线程 `1` 的 parser contract 单独测透。
本任务默认建立在 `T1-02 / R1 / I1` 已经验收的前提上；如果 parser/coercion 仍在频繁改动，不要把本任务与实现任务并行派发。
如果不在 `R1` 就补齐 parser regression tests，后续接入真实 JTWC 和 IBTrACS 样本时，很难判断是 raw-format 变化、清洗规则变化，还是共享契约被误改。
本任务默认以 `T1-01` 和 `T1-02` 的实现为基线，优先建立回归网，而不是扩大功能面。

漂移假设：
- 本任务假设 `storm_manifest_v0` 和 JTWC canonical 列集合已经冻结。
- 测试可能暴露 parser 或 coercion 实现缺口，但不应通过测试私自定义新 schema。
- 如果测试暴露出 `schema / CLI / artifact path` 层面的冲突，本任务只负责最小复现和记录，不私自裁决共享接口。

上下文文档：
- docs/project_status/PROJECT_STATUS.md
- docs/llm_execution_runbook.md
- docs/contracts/storm_manifest_v0.md
- tests/fixtures/README.md

上下文夹具：
- tests/fixtures/jtwc_minimal_raw.txt
- tests/fixtures/storm_manifest_v0_expected.csv

上下文代码：
- src/r34_forecast/data/labels/jtwc.py
- tests/test_fixture_consistency.py
- tests/test_contract_docs.py

允许修改范围：
- tests/

禁止修改：
- 不要在本任务中扩展 manifest writer、CLI、IBTrACS 集成范围
- 不要修改 `src/r34_forecast/data/labels/jtwc.py`；如果测试暴露 parser 缺陷，只做最小复现并建议回到 `T1-02 / R1 / I{n}`
- 不要修改 `src/r34_forecast/data/contracts.py`、`docs/contracts/`、`scripts/`
- 不要顺手修改未授权的共享 schema、split 规则、指标定义

输入：
- `T1-01` 和 `T1-02` 的 parser/coercion 实现
- 现有 fixture 与 contract tests 的覆盖盲区
- 后续真实样式很可能带来的 delimiter/header/坏值边界情况

输出物：
- 独立的线程 `1` parser 测试模块
- 必要时新增的最小 text fixture，用于覆盖 edge case

完成标准：
- 测试明确覆盖列标准化、缺列、unsupported format、时间/数值 coercion、storm id 规范化
- 失败信息能清楚区分 parser 失败、缺列失败和 dtype 失败
- 新增测试不会把未来真实数据兼容需求硬编码成错误的共享契约
- 产物可被下一线程直接消费

验证要求：
- 运行新增的 parser 相关测试，并至少补跑一次全量测试，命令使用 `& 'D:\miniconda\envs\r34_forecast\python.exe' -m pytest -q`
- 如新增 fixture，说明它验证的单一边界是什么，以及为什么不能从现有 fixture 推导

停止条件：
- 如果完成标准达成，则结束当前任务族本次迭代
- 如果测试暴露出共享 contract drift，只做最小复现和记录，然后停在边界
- 如果未达成但方向正确，则回传建议的下一次 `iteration`

协作要求：
- 优先补精准测试，不要为了追求覆盖率重写 parser 架构
- 允许顺手修一个直接导致测试失败的 parser 缺陷，但不要扩大到无关模块
- 回传时指出哪些风险已被测试锁住，哪些仍需真实数据验证

完成后请严格按下面格式回传：

[1]
task_id:
round:
iteration:
status:
artifact/version:
what changed:
verification:
current blocker:
recommended next iteration:
handoff to:
next action:
```

## T1-04 / R2 / I1

```text
你是线程 1。

本轮任务：T1-04 / R2 / I1
建议分支：codex/feat/T1-04-R2-I1-ibtracs-crosscheck
任务类型：执行

目标：
接入 IBTrACS 最小 cross-check，补齐 manifest-ready 字段生成前的 storm id / season / name 一致性检查，并输出可复用的 mismatch 定位结果。

任务背景：
`R1` 已经负责把 JTWC parser 和 canonical 值清洗稳定下来；`R2` 需要在不改 frozen schema 的前提下，把 IBTrACS 用作 cross-check 和 storm id harmonization 辅助。
本任务默认建立在 `T1-01 / T1-02 / T1-03` 已经验收的前提上；如果 parser 基线仍未稳定，先不要启动本任务。
当前 `src/r34_forecast/data/labels/ibtracs.py` 只有最小 crosswalk helper，尚未与线程 `1` 的实际解析链路结合。
本任务优先完成 join-key 语义和 mismatch 定位。如果真实 IBTrACS 样本仍未准备齐全，可以先补最小 fixture 与测试，再精确报告真实数据 blocker。

漂移假设：
- 本任务假设 `storm_manifest_v0` 的字段集合、artifact path 和 CLI contract 都已经冻结。
- 本任务可能发现的是 storm id / season / name 对齐问题，而不是共享 schema 漂移。
- 如果 cross-check 需求迫使你新增 manifest 字段、修改 artifact path 或改动 CLI 形状，立刻停在 contract boundary 并交回线程 `0`。

上下文文档：
- docs/project_status/PROJECT_STATUS.md
- docs/llm_execution_runbook.md
- docs/contracts/storm_manifest_v0.md
- tests/fixtures/README.md
- configs/data/default.yaml

上下文夹具：
- tests/fixtures/jtwc_minimal_raw.txt
- tests/fixtures/storm_manifest_v0_expected.csv

上下文代码：
- src/r34_forecast/data/labels/ibtracs.py
- src/r34_forecast/data/labels/jtwc.py
- src/r34_forecast/data/build_dataset/manifest.py

允许修改范围：
- src/r34_forecast/data/labels/ibtracs.py
- src/r34_forecast/data/build_dataset/manifest.py
- tests/

禁止修改：
- 不要在本任务里写 parquet artifact 或改 `scripts/build_manifest.py`
- 不要修改 `src/r34_forecast/data/contracts.py`、`docs/contracts/` 或 `sample_index`/`metrics` 逻辑
- 不要顺手修改未授权的共享 schema、split 规则、指标定义

输入：
- `T1-01` / `T1-02` 的 parser 与 coercion 结果
- 当前 `build_ibtracs_crosswalk()` 和 `normalize_storm_id()` 的实现
- `configs/data/default.yaml` 中的 basin 与 years 范围

输出物：
- 与线程 `1` 实际解析链路打通的 IBTrACS cross-check helper
- 至少一个最小 IBTrACS fixture 或等价测试输入
- 明确的 mismatch / missing-match 报告路径

完成标准：
- 可以对解析后的 JTWC 记录执行 storm id / season / name 级别的最小 cross-check
- `storm_name` 保持当前 frozen contract 语义；如果发现需要用 IBTrACS 回填 `storm_name` 才能继续，先停在 contract boundary 并交回线程 `0`
- mismatch 会被显式报告，而不是静默覆盖或丢弃
- 产物可被下一线程直接消费

验证要求：
- 运行 cross-check 相关测试，命令使用 `& 'D:\miniconda\envs\r34_forecast\python.exe' -m pytest -q`
- 证明基于 fixture 或最小真实样本，cross-check 输出不会改变 frozen manifest 字段集合

停止条件：
- 如果完成标准达成，则结束当前任务族本次迭代
- 如果真实 IBTrACS 输入缺失导致无法完成真实样本验证，先完成 helper 和测试，再精确回传 blocker
- 如果 cross-check 暴露共享 contract drift，立即停在边界并记录冲突点

协作要求：
- 优先做最小可解释的 cross-check，不要把 IBTrACS 集成扩成新的主数据源
- 如果需要新增 fixture，让它只验证一个 join 或 mismatch 边界
- 回传时分别说明“代码已完成的 cross-check 能力”和“仍等待真实数据验证的部分”

完成后请严格按下面格式回传：

[1]
task_id:
round:
iteration:
status:
artifact/version:
what changed:
verification:
current blocker:
recommended next iteration:
handoff to:
next action:
```

## T1-05 / R2 / I1

```text
你是线程 1。

本轮任务：T1-05 / R2 / I1
建议分支：codex/feat/T1-05-R2-I1-manifest-writer
任务类型：执行

目标：
把线程 `1` 的解析与 cross-check 结果组装成 `storm_manifest_v0`，并把 `scripts/build_manifest.py` 从 thin skeleton 接到真实包内实现上，同时保持脚本层薄、退出语义稳定。

任务背景：
当前 `scripts/build_manifest.py` 已经冻结了 CLI contract 和 `blocked_contract / pending_implementation` 语义，但真正的 manifest builder 和 writer 还没有落地。
本任务默认建立在 `T1-04 / R2 / I1` 已经验收的前提上；如果 cross-check 规则仍未稳定，不要提前接 CLI 实现。
本任务需要在不改变 CLI 形状、不把厚业务逻辑塞回脚本层的前提下，完成 manifest 组装、schema 校验、parquet 写出和最小 smoke path。
默认 canonical raw 目录目前仍可能为空，因此需要同时保留“缺输入即 blocked”的默认路径，以及“显式 override 输入时可生成 artifact”的可验证路径。

漂移假设：
- 本任务假设 `storm_manifest_v0` schema、artifact path 和 `build_manifest.py` 的 CLI 形状已经冻结。
- 本任务可能暴露实现缺口，但不应重新设计 CLI、artifact path 或 schema。
- 如果真实数据接入会迫使你修改共享 contract，停在 contract boundary 并交回线程 `0`。

上下文文档：
- docs/project_status/PROJECT_STATUS.md
- docs/llm_execution_runbook.md
- docs/contracts/storm_manifest_v0.md
- scripts/README.md
- tests/fixtures/README.md

上下文夹具：
- tests/fixtures/jtwc_minimal_raw.txt
- tests/fixtures/storm_manifest_v0_expected.csv

上下文代码：
- scripts/build_manifest.py
- src/r34_forecast/data/build_dataset/manifest.py
- src/r34_forecast/data/labels/jtwc.py
- src/r34_forecast/data/labels/ibtracs.py
- src/r34_forecast/utils/thin_cli.py

允许修改范围：
- src/r34_forecast/data/build_dataset/manifest.py
- src/r34_forecast/data/labels/
- scripts/build_manifest.py
- tests/

禁止修改：
- 不要修改 `src/r34_forecast/data/contracts.py`、`docs/contracts/` 或 `scripts/README.md` 中已冻结的入口职责
- 不要在脚本层写厚业务逻辑
- 不要顺手修改 sample-index、training、evaluation 模块
- 不要顺手修改未授权的共享 schema、split 规则、指标定义

输入：
- `T1-01` / `T1-02` 的 parser 与 dtype 规范化结果
- `T1-04` 的 IBTrACS cross-check 能力
- `ArtifactPaths.from_repo_root()` 与 `build_manifest.py` 当前的 thin CLI contract

输出物：
- 可复用的 manifest builder / writer 实现
- 接通后的 `build_manifest.py`
- 至少一个 manifest 写出 smoke test

完成标准：
- 通过显式输入 override 可以生成 schema-valid 的 `storm_manifest.parquet`
- 默认 canonical raw 输入缺失时，CLI 仍返回 `blocked_contract` 而不是伪成功
- manifest 组装补齐 `season`、固定 `basin`、`source="jtwc"`、`r34_mean`，且字段顺序与 frozen contract 对齐
- 产物可被下一线程直接消费

验证要求：
- 运行与 manifest builder/CLI 相关的测试，命令使用 `& 'D:\miniconda\envs\r34_forecast\python.exe' -m pytest -q`
- 提供一次 CLI smoke：显式传入最小输入和临时输出路径，证明生成的 parquet 读回后能通过 manifest schema 校验
- 同时证明不传 override 且 canonical raw 目录为空时，CLI 仍保留正确的阻塞语义

停止条件：
- 如果完成标准达成，则结束当前任务族本次迭代
- 如果只剩真实数据缺失导致的最终冒烟阻塞，先保留可验证的 fixture 路径，再精确回传 blocker
- 如果发现共享 contract drift，立刻停在边界并记录冲突点

协作要求：
- 保持 `scripts/build_manifest.py` 薄，只做参数桥接和 contract 状态输出
- 厚逻辑放进 `src/r34_forecast/data/build_dataset/` 或 `src/r34_forecast/data/labels/`
- 回传时明确 handoff 给哪些线程，以及它们应消费哪个 artifact/version

完成后请严格按下面格式回传：

[1]
task_id:
round:
iteration:
status:
artifact/version:
what changed:
verification:
current blocker:
recommended next iteration:
handoff to:
next action:
```

## T1-06 / R3 / I1

```text
你是线程 1。

本轮任务：T1-06 / R3 / I1
建议分支：codex/feat/T1-06-R3-I1-manifest-qc
任务类型：执行

目标：
在保持当前 frozen interface 不变的前提下，基于真实数据候选 `storm_manifest` 处理 anomaly、补齐 QC notes，并给出可冻结为 `storm_manifest_v1` 的稳定交付。

任务背景：
这里的 `storm_manifest_v1` 指数据集冻结里程碑，不是新的 schema 版本。
当前共享接口仍然是 `storm_manifest_v0`；只有在真实数据跑通、primary key 与 required fields 检查稳定、异常项被归类后，线程 `1` 才应把产物提升为 `v1` 候选并交给线程 `0` 记录状态。
本任务默认建立在 `T1-05 / R2 / I1` 已经验收且产出了真实数据 manifest 候选的前提上；如果前置条件不满足，应直接回传 blocker。
如果此时还没有真实数据候选 manifest、真实 cross-check 结果或 anomaly list，本任务不应被强行完成，而应明确回传 blocker。

漂移假设：
- 本任务假设 `storm_manifest_v0` schema、CLI contract 和 artifact path 继续保持冻结。
- 本任务只处理数据级 anomaly 和 QC 结论，不负责引入新的列、路径或 CLI 语义。
- 如果 anomaly 处理要求修改共享字段集合或 artifact path，立即停在 contract boundary 并交回线程 `0`。

上下文文档：
- docs/project_status/PROJECT_STATUS.md
- docs/llm_execution_runbook.md
- docs/contracts/storm_manifest_v0.md
- tests/fixtures/README.md

上下文夹具：
- tests/fixtures/jtwc_minimal_raw.txt
- tests/fixtures/storm_manifest_v0_expected.csv

上下文代码：
- src/r34_forecast/data/build_dataset/manifest.py
- src/r34_forecast/data/labels/jtwc.py
- src/r34_forecast/data/labels/ibtracs.py
- scripts/build_manifest.py

允许修改范围：
- src/r34_forecast/data/build_dataset/manifest.py
- src/r34_forecast/data/labels/
- tests/

禁止修改：
- 不要修改 `src/r34_forecast/data/contracts.py`、`docs/contracts/` 或 CLI 入口名/参数
- 不要修改 `docs/project_status/` 下文件；QC 说明默认只通过 handoff reply 交付，除非线程 `0` 另行授权明确文件路径
- 不要把数据级 QC 结论偷换成新的共享 schema
- 不要顺手修改 sample-index、training、evaluation 模块
- 不要顺手修改未授权的共享 schema、split 规则、指标定义

输入：
- `T1-05` 产出的真实数据 manifest 候选
- 真实 JTWC / IBTrACS 冒烟结果和 anomaly list
- manifest 的 primary key、required fields 和 cross-check 输出

输出物：
- 处理过 anomaly 的稳定 manifest 构建逻辑
- 一份最小 QC notes，默认作为结构化 handoff reply 的一部分交付
- 可冻结为 `storm_manifest_v1` 的 artifact/version 结论

完成标准：
- 真实数据 manifest 候选经过 duplicate key、required field、cross-check anomaly 检查后可稳定复现
- 所有仍存在的异常都被归类为 blocker、已接受风险或后续迭代项，而不是留成隐性问题
- `storm_manifest_v1` 的“v1”仅体现在数据冻结结论与 handoff，不引入新的 schema 或 path
- 产物可被下一线程直接消费

验证要求：
- 运行与 manifest/QC 相关的测试，命令使用 `& 'D:\miniconda\envs\r34_forecast\python.exe' -m pytest -q`
- 至少执行一次真实数据 smoke，检查 primary key 唯一性、required columns 非空和 cross-check anomaly 摘要
- QC notes 必须写明哪些异常已解决、哪些异常仍阻塞、哪些异常被明确接受

停止条件：
- 如果完成标准达成，则结束当前任务族本次迭代
- 如果缺少真实数据候选 manifest 或 anomaly 输入，直接回传 blocker，不要伪造 `v1`
- 如果 anomaly 处理触发共享 contract drift，立即停在边界并记录冲突点

协作要求：
- 把 `v1` 当作数据冻结里程碑，不要误当作 schema 升级
- 优先整理 anomaly 结论和复现路径，不要在本任务中发散到新的数据产品设计
- 回传时明确 handoff 给线程 `0/2/3/6` 的内容分别是什么

完成后请严格按下面格式回传：

[1]
task_id:
round:
iteration:
status:
artifact/version:
what changed:
verification:
current blocker:
recommended next iteration:
handoff to:
next action:
```


