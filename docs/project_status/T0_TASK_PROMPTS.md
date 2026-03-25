# T0 Task Prompts

Last updated: `2026-03-25`
Purpose: `ready-to-dispatch prompts for thread 0 coordination tasks`
Template source: [TASK_PROMPT_TEMPLATE.md](./TASK_PROMPT_TEMPLATE.md)

## Usage note

- `T0-01` to `T0-04` are first-pass prompts for `R1 / I1`.
- `T0-05` is the first-pass coordinator refresh prompt. For later iterations, keep the same task family and only advance `round` and `iteration`.
- If a dependency boundary changes, update [PROJECT_STATUS.md](./PROJECT_STATUS.md) before dispatching the next round.
- All prompts below follow the plan-drift rules in [PROJECT_STATUS.md](./PROJECT_STATUS.md); if shared contracts conflict, stop at the contract boundary and route the decision back through thread `0`.
- Before dispatch, add `docs/llm_execution_runbook.md`, the matching file in `docs/contracts/`, and the relevant files in `tests/fixtures/` to the task context.

## T0-01 / R1 / I1

```text
你是线程 0。

本轮任务：T0-01 / R1 / I1
任务类型：执行

目标：
冻结 `storm_manifest` 的 canonical schema，在代码和文档中形成单一真源，供线程 `1/3/6` 直接消费。

任务背景：
当前仓库已经有 `storm_manifest` 相关字段和校验逻辑，但字段定义分散在标签模块、manifest 校验模块和状态文档中，还没有在代码和文档里统一冻结。
如果现在不先锁定字段名、必填列、衍生列和版本边界，后续 manifest writer、sample-index builder 和 evaluation 会在接口上发生漂移。

漂移假设：
- 本任务默认会发现并裁决 `storm_manifest` 的 `shared_contract_drift`，而不是假设现有定义已经冻结。
- 已知偏差是字段定义分散在 `labels`、`build_dataset` 和状态文档中，可能出现漏列、同名异义或衍生列口径不一致。
- 如果冲突已经外溢到 `sample_index`、`metrics` 或下游 artifact 设计，先停在 manifest 共享契约边界，再由线程 `0` 统一裁决。

上下文文档：
- docs/project_status/PROJECT_STATUS.md
- docs/project_architecture.md
- docs/plans/r34_forecast_engineering_implementation_plan.md

上下文代码：
- src/r34_forecast/data/contracts.py
- src/r34_forecast/data/build_dataset/manifest.py
- src/r34_forecast/data/labels/jtwc.py

允许修改范围：
- src/r34_forecast/data/contracts.py
- src/r34_forecast/data/build_dataset/manifest.py
- docs/project_architecture.md
- docs/project_status/PROJECT_STATUS.md

禁止修改：
- 不要实现 `parse_best_track_table()` 的原始文件解析细节
- 不要修改 `sample_index`、`metrics`、模型接口相关代码
- 不要顺手修改未授权的共享 schema、split 规则、指标定义

输入：
- 当前 `MANIFEST_REQUIRED_COLUMNS`、`compute_r34_mean()` 和 manifest 校验逻辑
- 当前 JTWC 规范化列名和 required columns
- `PROJECT_STATUS.md` 中关于 `storm_manifest` 的消费者和 blocker 描述

输出物：
- 冻结后的 `storm_manifest` schema 常量或等价代码级契约
- 对应的文档更新，明确 required columns、derived fields、artifact 命名与版本语义

完成标准：
- `storm_manifest` 的 required columns、optional columns、derived fields 在代码和文档中一致
- 下游线程能明确知道 `storm_id`、`time`、`lat`、`lon`、`vmax`、四象限 `R34` 以及 `r34_mean` 的 canonical 名称与含义
- 产物可被下一线程直接消费

验证要求：
- 逐项对照代码和文档，确认字段列表无冲突
- `validate_manifest_frame()` 只依赖冻结后的 canonical 字段名
- 明确本任务完成后交接给哪些线程以及它们依赖的字段

停止条件：
- 如果完成标准达成，则结束当前任务族本次迭代
- 如果发现 `schema / split / metrics / CLI / artifact path` 冲突且无法在当前授权范围内完成统一裁决，则停在共享契约边界，并回传 drift 分类、冲突点和受影响线程
- 如果未达成但方向正确，则回传建议的下一次 `iteration`

协作要求：
- 如果发现阻塞，先最小化定位问题，再明确指出阻塞点
- 如果依赖未满足，不要擅自扩大修改范围
- 不要重构与本任务无关的模块

完成后请严格按下面格式回传：

[0]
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

## T0-02 / R1 / I1

```text
你是线程 0。

本轮任务：T0-02 / R1 / I1
任务类型：执行

目标：
冻结 `sample_index` 的 canonical schema、target 命名和 split 规则，在代码和文档中形成统一约定，供线程 `3/4/5/6` 直接消费。

任务背景：
当前仓库已有 target 列命名 helper、split leakage check 和 dataset-side sample contract，但 `sample_index` 的完整字段集合、metadata 范围和 split 约束还没有在一个地方正式冻结。
如果不先统一 `sample_id`、`t0`、`input_times`、targets、split、metadata 字段，训练、评估和主模型线程会在 batch I/O 和结果导出上产生分歧。

漂移假设：
- 本任务默认可能发现 `sample_index` 的 `shared_contract_drift`，尤其是在 target 命名、split 规则和训练侧样本字段之间。
- 已知偏差是 helper 函数、dataset contract 和配置文件都在描述同一接口，但还没有单一真源。
- 如果冲突已经影响到主模型 batch contract 或评估导出接口，先停在 `sample_index` 共享契约边界，再由线程 `0` 统一裁决。

上下文文档：
- docs/project_status/PROJECT_STATUS.md
- docs/project_architecture.md
- docs/plans/r34_forecast_engineering_implementation_plan.md

上下文代码：
- src/r34_forecast/data/build_dataset/sample_index.py
- src/r34_forecast/datasets/r34_sequence.py
- configs/data/default.yaml

允许修改范围：
- src/r34_forecast/data/build_dataset/sample_index.py
- src/r34_forecast/datasets/r34_sequence.py
- configs/data/default.yaml
- docs/project_architecture.md
- docs/project_status/PROJECT_STATUS.md

禁止修改：
- 不要实现完整的 sample-index builder
- 不要修改 `storm_manifest` schema、本轮之外的模型 batch contract、评估指标定义
- 不要顺手修改未授权的共享 schema、split 规则、指标定义

输入：
- 当前 `target_column_name()`、`build_target_column_map()` 和 `validate_split_non_overlap()` 逻辑
- `R34SequenceSample` 当前字段约定
- 数据配置中的 horizons 和 train/val/test 年份划分

输出物：
- 冻结后的 `sample_index` schema 定义
- 明确的 target 列命名规则和 split assignment 规则文档

完成标准：
- `sample_index` 的 required columns、optional metadata、target 列命名和 split 规则在代码与文档中一致
- 线程 `4/5/6` 能直接基于冻结后的字段开始 baseline、model 和 eval 设计
- 产物可被下一线程直接消费

验证要求：
- `build_target_column_map()` 与配置中的 horizons 一一对应
- `validate_split_non_overlap()` 与文档中定义的 split 规则一致
- `R34SequenceSample` 中暴露给训练侧的字段与 `sample_index` 文档描述一致

停止条件：
- 如果完成标准达成，则结束当前任务族本次迭代
- 如果发现 `schema / split / metrics / CLI / artifact path` 冲突且无法在当前授权范围内完成统一裁决，则停在共享契约边界，并回传 drift 分类、冲突点和受影响线程
- 如果未达成但方向正确，则回传建议的下一次 `iteration`

协作要求：
- 如果发现阻塞，先最小化定位问题，再明确指出阻塞点
- 如果依赖未满足，不要擅自扩大修改范围
- 不要重构与本任务无关的模块

完成后请严格按下面格式回传：

[0]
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

## T0-03 / R1 / I1

```text
你是线程 0。

本轮任务：T0-03 / R1 / I1
任务类型：执行

目标：
建立 `tests/` 骨架，为 manifest、sample_index、metrics、paths 提供第一批 contract tests 和 smoke tests。

任务背景：
当前仓库没有 `tests/` 目录，导致共享接口没有快速回归保护。
在多个线程并行推进之前，需要先建立最小测试骨架，至少覆盖 schema contract、基本指标和路径发现逻辑，降低接口漂移和无意回归风险。

漂移假设：
- 本任务默认依赖 `T0-01` 和 `T0-02` 的候选共享契约，但测试本身也可能提前暴露 `shared_contract_drift`。
- 已知偏差是代码接口部分存在、测试骨架缺失，导致“当前真实行为”和“计划中的预期行为”还没有被显式校验。
- 如果测试暴露出 `schema / split / metrics / path` 冲突，本任务只负责最小化复现并记录，不在测试中私自定义新的 canonical 行为。

上下文文档：
- docs/project_status/PROJECT_STATUS.md
- docs/project_architecture.md
- docs/plans/r34_forecast_engineering_implementation_plan.md

上下文代码：
- src/r34_forecast/data/build_dataset/manifest.py
- src/r34_forecast/data/build_dataset/sample_index.py
- src/r34_forecast/eval/metrics.py
- src/r34_forecast/utils/paths.py

允许修改范围：
- tests/
- pyproject.toml
- docs/project_status/PROJECT_STATUS.md

禁止修改：
- 不要在本任务中重写数据构建、训练、评估主流程
- 不要修改模型实现、JTWC 解析器、图像构建逻辑
- 不要顺手修改未授权的共享 schema、split 规则、指标定义

输入：
- 已冻结或待冻结的 manifest/sample_index contract
- 当前 `metrics` 与 `paths` 模块的公开接口
- 当前环境关于 `PyYAML` 和 `pytest` 的已知 blocker

输出物：
- `tests/` 目录及最小测试文件骨架
- 至少覆盖 manifest contract、sample_index contract、metrics、paths 的测试集合

完成标准：
- 存在统一的 `tests/` 入口，后续线程可在其上继续扩展
- 测试文件结构清晰，命名可直接支撑 `pytest`
- 产物可被下一线程直接消费

验证要求：
- 在依赖满足的前提下，给出 `pytest -q` 的目标执行方式
- 至少运行语法级检查，例如 `python -m compileall src tests`
- 如果环境阻塞测试执行，必须回传精确 blocker，而不是跳过说明

停止条件：
- 如果完成标准达成，则结束当前任务族本次迭代
- 如果发现 `schema / split / metrics / CLI / artifact path` 冲突且无法在当前授权范围内完成统一裁决，则停在共享契约边界，并回传 drift 分类、冲突点和受影响线程
- 如果未达成但方向正确，则回传建议的下一次 `iteration`

协作要求：
- 如果发现阻塞，先最小化定位问题，再明确指出阻塞点
- 如果依赖未满足，不要擅自扩大修改范围
- 不要重构与本任务无关的模块

完成后请严格按下面格式回传：

[0]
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

## T0-04 / R1 / I1

```text
你是线程 0。

本轮任务：T0-04 / R1 / I1
任务类型：执行

目标：
定义 `build`、`train`、`eval` 薄 CLI 的稳定合同，使后续线程通过统一入口交接，而不是直接耦合内部模块。

任务背景：
当前 `scripts/` 目录只有计划说明，没有可分发的 CLI 合同。
如果不先固定入口名称、参数约定、输入输出和 artifact 布局，后续数据、baseline 和 evaluation 线程会分别发明自己的调用方式，导致 handoff 成本变高。

漂移假设：
- 本任务默认可能发现 `CLI / artifact path` 相关的 `shared_contract_drift`，因为脚本入口仍停留在计划层。
- 已知偏差是工程计划、`scripts/README.md` 和当前代码中的可执行入口还没有真正收口到同一合同。
- 如果发现冲突已经超出 CLI 边界并牵涉 schema、metrics 或训练实现，先冻结入口合同与依赖关系，再由线程 `0` 决定是否升级为更大设计变更。

上下文文档：
- docs/project_status/PROJECT_STATUS.md
- docs/project_architecture.md
- scripts/README.md
- docs/plans/r34_forecast_engineering_implementation_plan.md

上下文代码：
- src/r34_forecast/train/config.py
- src/r34_forecast/utils/paths.py
- src/r34_forecast/data/contracts.py

允许修改范围：
- scripts/
- docs/project_architecture.md
- docs/project_status/PROJECT_STATUS.md

禁止修改：
- 不要在脚本中实现厚业务逻辑
- 不要启动正式训练或编写主模型 forward
- 不要顺手修改未授权的共享 schema、split 规则、指标定义

输入：
- `scripts/README.md` 中规划的 6 个入口名
- 当前配置加载方式和 artifact path contract
- 工程实施文档中关于 build/train/eval 的阶段划分

输出物：
- 清晰的 CLI contract 文档或薄脚本骨架
- 对每个入口的输入参数、默认配置来源、输出物和退出语义说明

完成标准：
- `build_manifest`、`build_image_cube`、`build_sample_index`、`train_baseline`、`train_main_model`、`evaluate_run` 六个入口名称和职责边界固定
- 每个入口都明确依赖的输入产物和生成的输出产物
- 产物可被下一线程直接消费

验证要求：
- 脚本命名与 `PROJECT_STATUS.md`、`scripts/README.md`、工程计划保持一致
- 入口 contract 不重复承载业务逻辑，只做薄封装与参数桥接
- 明确哪些入口已经可以先建骨架，哪些必须等待上游依赖冻结

停止条件：
- 如果完成标准达成，则结束当前任务族本次迭代
- 如果发现 `schema / split / metrics / CLI / artifact path` 冲突且无法在当前授权范围内完成统一裁决，则停在共享契约边界，并回传 drift 分类、冲突点和受影响线程
- 如果未达成但方向正确，则回传建议的下一次 `iteration`

协作要求：
- 如果发现阻塞，先最小化定位问题，再明确指出阻塞点
- 如果依赖未满足，不要擅自扩大修改范围
- 不要重构与本任务无关的模块

完成后请严格按下面格式回传：

[0]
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

## T0-05 / R1 / I1

```text
你是线程 0。

本轮任务：T0-05 / R1 / I1
任务类型：执行

目标：
刷新当前 round 的 blockers、artifact/version、handoff notes 和优先级，确保 `PROJECT_STATUS.md` 始终是唯一可信的协调面板。

任务背景：
`T0-05` 是线程 0 的 recurring coordination task。
每次有任务进入新 iteration、出现 blocker、解除 blocker 或形成可 handoff 产物时，都需要同步更新状态板；否则下游线程会基于过期信息启动工作。

漂移假设：
- 本任务默认会持续发现和记录 `minor_drift`、`shared_contract_drift`、`major_design_change`。
- 已知偏差是计划文档、架构文档、状态板和代码推进节奏可能不同步，因此线程 `0` 必须负责裁决“当前哪一份是 canonical”。
- 任何共享契约漂移都不能只停留在口头结论，必须落成最小 drift record 并给出 affected threads 与 resume condition。

上下文文档：
- docs/project_status/PROJECT_STATUS.md
- docs/project_status/TASK_PROMPT_TEMPLATE.md
- experiments/experiment_registry.csv

上下文代码：
- src/r34_forecast/utils/registry.py
- src/r34_forecast/utils/paths.py

允许修改范围：
- docs/project_status/PROJECT_STATUS.md
- experiments/experiment_registry.csv

禁止修改：
- 不要修改 `src/` 下业务逻辑代码
- 不要在本任务里冻结或变更新的 schema、split、metrics 定义
- 不要顺手修改未授权的共享 schema、split 规则、指标定义

输入：
- 最新的线程 handoff 回传
- 当前 blocker、artifact/version、priority queue 状态
- 是否有新的 frozen run 需要登记到 experiment registry
- 所有新出现的 drift 线索，包括 `change type`、`what conflicted`、`affected threads` 和 `resume condition`

输出物：
- 刷新后的 `PROJECT_STATUS.md`
- 如有 frozen run，则同步后的 `experiment_registry`
- 明确的下一轮 handoff notes 和推荐 next action
- 如有 drift，则补齐最小 drift record 和 downstream pause/resume 建议

完成标准：
- 线程板、priority queue、blocker 表和 artifact 状态彼此一致
- 所有新增 blocker、解除 blocker、版本提升和 handoff 都已同步
- 新出现的 drift 已被分类为 `minor_drift`、`shared_contract_drift` 或 `major_design_change`，并附带 affected threads 与 resume condition
- 产物可被下一线程直接消费

验证要求：
- 检查 `task_id / round / iteration` 在各区块中的表述一致
- 检查 thread board 与 detailed task board 没有互相矛盾
- 只有在 run 真正冻结后才更新 experiment registry
- 检查 drift decision 已写清 canonical source、affected threads 和 resume condition

停止条件：
- 如果完成标准达成，则结束当前任务族本次迭代
- 如果发现新的 `shared_contract_drift` 或 `major_design_change`，先完成记录、暂停建议和裁决归属，再决定是否结束当前迭代
- 如果未达成但方向正确，则回传建议的下一次 `iteration`

协作要求：
- 如果发现阻塞，先最小化定位问题，再明确指出阻塞点
- 如果依赖未满足，不要擅自扩大修改范围
- 不要重构与本任务无关的模块

完成后请严格按下面格式回传：

[0]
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



