# TASK_PROMPT_TEMPLATE

Last updated: `2026-03-25`
Purpose: `reusable prompt templates for task dispatch across threads`

## 1. Usage rules

Use these templates to dispatch work by `task_id + round + iteration`, not by thread name alone.

- One prompt should correspond to one concrete task iteration.
- One prompt should define one primary writable scope.
- One concrete task iteration should normally map to one short Git branch named `type/T4-01-R1-I1-topic`.
- Always include both context docs and context code paths.
- Always state forbidden edits explicitly.
- Always require a structured handoff reply.
- If a task spans multiple rounds, reuse the same `task_id` and only advance `round` when dependencies change.
- If a task repeats under the same dependency stage, keep the same `task_id` and `round`, and only advance `iteration`.
- If the current codebase conflicts with the original plan or architecture, do not silently choose one side; record the drift and escalate according to `PROJECT_STATUS.md`.
- Every prompt that touches a shared contract must reference `docs/llm_execution_runbook.md`, the relevant file in `docs/contracts/`, and at least one concrete fixture in `tests/fixtures/`.

Drift-handling requirements for dispatch:

- State whether the task assumes an already-frozen shared contract or may discover contract drift.
- If known drift already exists, include it in `background` or `previous findings`.
- If a task discovers `schema / split / metrics / CLI / artifact path` drift, the task must stop at the contract boundary and hand control back to thread `0`.
- Do not ask downstream threads to continue against an interface that is known to be in conflict.

Recommended dispatch fields:

- `thread_id`
- `task_id`
- `round`
- `iteration`
- `goal`
- `suggested branch`
- `context docs`
- `context fixtures`
- `context code`
- `write scope`
- `do not modify`
- `inputs`
- `deliverables`
- `done criteria`
- `verification`
- `previous findings`
- `stop condition`
- `handoff to`
- `reply format`

## 2. Standard execution template

Use this for a first pass such as `I1`.

```text
你是线程 {thread_id}。

本轮任务：{task_id} / {round} / {iteration}
任务类型：执行

目标：
{goal}

任务背景：
{background}

上下文文档：
- {doc_path_1}
- {doc_path_2}
- {doc_path_3}

上下文夹具：
- {fixture_path_1}
- {fixture_path_2}

上下文代码：
- {code_path_1}
- {code_path_2}
- {code_path_3}

允许修改范围：
- {write_scope_1}
- {write_scope_2}

禁止修改：
- {forbidden_scope_1}
- {forbidden_scope_2}
- 不要顺手修改未授权的共享 schema、split 规则、指标定义

输入：
- {input_1}
- {input_2}

输出物：
- {deliverable_1}
- {deliverable_2}

完成标准：
- {done_criteria_1}
- {done_criteria_2}
- 产物可被下一线程直接消费

验证要求：
- {verification_1}
- {verification_2}

停止条件：
- 如果完成标准达成，则结束当前任务族本次迭代
- 如果未达成但方向正确，则回传建议的下一次 `iteration`

协作要求：
- 如果发现阻塞，先最小化定位问题，再明确指出阻塞点
- 如果依赖未满足，不要擅自扩大修改范围
- 不要重构与本任务无关的模块

完成后请严格按下面格式回传：

[{thread_id}]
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

## 3. Iteration template

Use this when the same task family continues under the same round, for example `T4-05 / R3 / I2`.

```text
你是线程 {thread_id}。

继续任务族：{task_id} / {round} / {iteration}
上一迭代：{previous_iteration}
上一迭代状态：{previous_status}
上一迭代产出：{previous_artifact}
上一迭代结论：
- {previous_finding_1}
- {previous_finding_2}

本次迭代只处理以下目标：
- {goal_1}
- {goal_2}

保持不变的约束：
- {stable_constraint_1}
- {stable_constraint_2}

沿用上下文文档：
- {doc_path_1}
- {doc_path_2}

沿用上下文夹具：
- {fixture_path_1}

沿用上下文代码：
- {code_path_1}
- {code_path_2}

本次允许修改范围：
- {write_scope_1}

本次禁止修改：
- {forbidden_scope_1}
- 不要回滚其他线程已经完成的改动
- 不要为了优化本任务而修改未授权接口

本次输入：
- {input_1}
- {input_2}

本次输出物：
- {deliverable_1}

本次完成标准：
- {done_criteria_1}
- {done_criteria_2}

停止条件：
- 达到固定 acceptance criteria 后停止继续迭代
- 如果仍未达到，请明确是继续 `I{n+1}` 还是升级为 blocker

特别要求：
- 优先延续上一迭代产物，不要重做已完成部分
- 只修正与本次目标直接相关的部分
- 说明本次迭代相比上一迭代净新增了什么

完成后请严格按下面格式回传：

[{thread_id}]
task_id:
round:
iteration:
status:
artifact/version:
what changed this iteration:
verification:
what remains unstable:
current blocker:
recommended next iteration:
handoff to:
next action:
```

## 4. Continue-round template

Use this when a task family advances to a new dependency stage, for example from `R1` to `R2`.

```text
你是线程 {thread_id}。

继续任务：{task_id} / {new_round} / {iteration}
上一阶段：{previous_round}
上一阶段产出：{previous_artifact}

进入新 round 的原因：
- {reason_1}
- {reason_2}

本轮目标：
- {goal_1}
- {goal_2}

上下文文档：
- {doc_path_1}
- {doc_path_2}

上下文夹具：
- {fixture_path_1}

上下文代码：
- {code_path_1}
- {code_path_2}

允许修改范围：
- {write_scope_1}

禁止修改：
- {forbidden_scope_1}
- 不要回滚上一阶段已经验收的结果

输入：
- {input_1}
- {input_2}

输出物：
- {deliverable_1}

完成标准：
- {done_criteria_1}
- {done_criteria_2}

完成后请严格按下面格式回传：

[{thread_id}]
task_id:
round:
iteration:
status:
artifact/version:
what changed this round:
verification:
what remains:
current blocker:
handoff to:
next action:
```

## 5. Acceptance and integration template

Use this for coordinator review, merge-readiness checks, or handoff validation.

```text
你是线程 0。

验收任务：{task_id} / {round} / {iteration}
验收对象线程：{owner_thread}
验收对象产物：{artifact_name}

验收目标：
- 确认产物满足完成标准
- 确认没有越权修改共享接口
- 确认下一线程可以直接接手
- 确认是否需要下一次 iteration

验收依据文档：
- {doc_path_1}
- {doc_path_2}

验收依据夹具：
- {fixture_path_1}

验收依据代码：
- {code_path_1}
- {code_path_2}

重点检查：
- {check_1}
- {check_2}
- {check_3}

验收输出：
- `accepted` 或 `rework`
- 必要时补充 blocker 和返工建议
- 更新 `PROJECT_STATUS.md`

请严格按下面格式回传：

[0]
task_id:
round:
iteration:
review_status:
accepted artifact/version:
key findings:
need another iteration:
blocker:
handoff to:
next action:
```

## 6. Minimal quick-dispatch template

Use this only for very small and low-risk tasks.

```text
你是线程 {thread_id}。

任务：{task_id} / {round} / {iteration}
目标：{goal}
上下文文档：{doc_path}
上下文代码：{code_path}
允许修改：{write_scope}
禁止修改：共享 schema、split、metrics 定义
输出物：{deliverable}
完成标准：{done_criteria}

回传格式：
[{thread_id}]
task_id:
round:
iteration:
status:
artifact/version:
what changed:
current blocker:
recommended next iteration:
next action:
```

## 7. Suggested fill-in checklist

Before dispatching a prompt, make sure you have filled in:

- exact `task_id`, `round`, and `iteration`
- `docs/llm_execution_runbook.md`
- at least `1-3` context docs including the relevant file in `docs/contracts/`
- at least `1` concrete fixture path in `tests/fixtures/`
- at least `1-3` relevant code paths
- explicit writable scope
- explicit forbidden scope
- concrete deliverables
- concrete done criteria
- explicit acceptance or stop condition
- expected handoff target
- previous findings if this is not `I1`

If one of these is still unclear, update `PROJECT_STATUS.md` first, then dispatch.

