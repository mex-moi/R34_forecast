# R34 工程实现详细计划

## 1. 文档目标

本文件用于把 R34 预报项目从研究规划进一步落地为可执行的工程实施方案，覆盖：

- 数据下载与原始数据管理
- 数据清洗与标准化
- 中间产物构建
- 数据管线搭建
- 多级模型实现
- Lightning 训练框架
- SLURM 作业组织
- 测试、评估与结果报告

默认工程前提如下：

- 海盆：西北太平洋
- 标签：`R34_mean`
- 输入：Himawari-8/9 多通道红外/水汽图像
- 预报时效：`0/6/12/18/24h`
- 训练框架：PyTorch Lightning
- 计算环境：SLURM 服务器
- 存储策略：共享盘主存储
- 阶段策略：数据优先

---

## 2. 总体工程目标

目标是在当前仓库骨架上，建立一条可冻结、可回放、可扩展的端到端工程链路：

```text
下载/清洗 -> storm_manifest -> image_cube -> sample_index
-> baseline suite -> 多级主模型 -> 统一评估与报告
```

第一里程碑不是直接追求论文最优结果，而是先冻结以下 3 个核心数据资产：

- `storm_manifest_v1`
- `image_cube_v1`
- `sample_index_v1`

在冻结数据上跑通：

- `Persistence`
- `Linear Trend`
- `Single-frame CNN`

然后再进入：

- 时序单尺度模型
- 双尺度主模型
- 多任务与不确定性模型

---

## 3. 基础设施与作业规范

## 3.1 配置体系

工程固定保留 4 类配置：

### A. 数据配置
用于定义：
- 数据年份
- 主/辅标签源
- 输入通道
- 历史窗口长度
- 目标时效
- 训练/验证/测试划分

### B. 模型配置
用于定义：
- 模型结构
- 编码器参数
- 时序模块参数
- 预测头配置
- 优化器与训练超参数

### C. 评估配置
用于定义：
- 主指标
- 分组评估维度
- 个例分析数量
- 不确定性评估指标

### D. 集群配置
用于定义：
- `raw_root`
- `interim_root`
- `processed_root`
- `experiments_root`
- `slurm_log_root`
- 分区
- GPU 数
- CPU 数
- 内存
- walltime

---

## 3.2 CLI 入口规范

固定 6 个工程入口：

- `build_manifest`
- `build_image_cube`
- `build_sample_index`
- `train_baseline`
- `train_main_model`
- `evaluate_run`

后续可补：

- `submit_slurm`
- `run_smoke_test`
- `export_case_studies`

原则：

- 每个 CLI 只做一件主事
- 支持断点续跑
- 支持显式传入配置路径和版本号
- 运行结果必须落盘并写入实验记录

---

## 3.3 版本规范

统一版本命名方式：

- `storm_manifest_v{n}`
- `image_cube_v{n}`
- `sample_index_v{n}`
- `baseline_suite_v{n}`
- `single_frame_v{n}`
- `dual_scale_v{n}`

每个训练结果必须显式绑定：

- 数据版本
- 配置版本
- 模型版本
- 评估版本

禁止出现“结果好像是基于旧数据跑的，但说不清是哪一版”的情况。

---

## 4. 数据下载与原始数据管理

## 4.1 标签下载链路

标签主链路固定为：

- `JTWC Best Track` 作为主标签源
- `IBTrACS` 作为辅助交叉核验源

下载与接入必须支持 3 种模式：

1. 共享盘已有原始文件
2. 手工放置原始文件
3. 脚本根据下载清单自动抓取

原因：

- 外部数据站点可能不稳定
- 部分文件可能需要人工整理
- 工程不能把“在线下载成功”当作唯一前提

---

## 4.2 卫星图像下载链路

卫星数据主链路固定为：

- `Himawari-8/9 AHI`

首版仅覆盖以下 6 个通道：

- `B08`
- `B09`
- `B10`
- `B11`
- `B13`
- `B15`

下载阶段先生成：

- `download_manifest.parquet` 或等价清单

字段至少包括：

- `storm_id`
- `time`
- `channel`
- `source`
- `remote_path`
- `local_path`
- `status`
- `checksum`

训练阶段不允许临时拉取图像数据。

---

## 4.3 原始数据管理原则

### 原则 1：`raw/` 只放原始数据
- 不在 `raw/` 下修改原始文件内容
- 不重命名源文件，除非必须做镜像映射

### 原则 2：附加信息写 sidecar
- 例如下载状态、来源记录、校验信息

### 原则 3：下载失败必须有报告
- 允许部分失败
- 但必须生成失败列表和覆盖率统计

### 原则 4：年份覆盖不足不得进入正式清洗阶段
- 数据优先阶段必须先保证年份和风暴覆盖

---

## 5. 数据清洗与标准化

## 5.1 `storm_manifest.parquet`

这是第一个核心中间产物。

最小字段固定为：

- `storm_id`
- `storm_name`
- `time`
- `season`
- `basin`
- `lat`
- `lon`
- `vmax`
- `r34_ne`
- `r34_se`
- `r34_sw`
- `r34_nw`
- `r34_mean`
- `source`

若后续需要补充 `storm_type`、`land_flag`、`quality_flag` 或 `source_version`，应作为未来扩展字段单独评估，不属于当前冻结的 `storm_manifest_v0`。

构建顺序固定为：

1. 解析 JTWC 原始文件
2. 标准化列名
3. 统一时间为 UTC
4. 检查 R34 合法性
5. 计算 `r34_mean`
6. 用 IBTrACS 做 storm id 和时间交叉核验
7. 整理 anomaly 分类与 QC notes
8. 输出 `storm_manifest_v1`

---

## 5.2 `image_cube.zarr`

这是第二个核心中间产物。

固定维度：

- `storm_id`
- `time`
- `scale`
- `channel`
- `y`
- `x`

其中：

- `scale` 只允许 `inner`
- `scale` 只允许 `outer`

这里的含义是整体仅允许两个尺度标签：

- `inner`
- `outer`

必须写入属性：

- 通道名
- 标准化方式
- 裁剪尺寸
- 缺测填充值
- 构建时间
- 构建版本

裁剪规则固定为：

- 中心点来自 best-track 插值位置
- 双尺度同步裁剪
- 每小时一帧
- 历史 6 小时共 7 帧

---

## 5.3 `sample_index.parquet`

这是第三个核心中间产物，也是训练的唯一样本入口。

最小字段固定为：

- `sample_id`
- `storm_id`
- `t0`
- `input_times`
- `split`
- `target_r34_0h`
- `target_r34_6h`
- `target_r34_12h`
- `target_r34_18h`
- `target_r34_24h`
- `target_vmax`
- `data_version`
- `quality_flag`

样本生成逻辑固定为：

- 输入来自 `t0-6h` 到 `t0`
- 输出为未来 `0/6/12/18/24h`
- 训练/验证/测试按风暴划分
- 同一风暴不得跨 split

若出现 split 泄漏，样本索引直接视为构建失败。

---

## 5.4 数据冻结点

固定 3 个冻结点：

### Freeze 1
- `storm_manifest freeze`

### Freeze 2
- `image_cube freeze`

### Freeze 3
- `sample_index freeze`

只有完成 `sample freeze`，才允许进入正式训练和主实验。

---

## 6. 数据管线与模块职责

## 6.1 `data/labels`

职责：

- JTWC 解析
- IBTrACS 交叉核验
- 列标准化
- 时间与 storm id 规范化

不负责：

- 图像读取
- 图像裁剪
- 训练样本拼接

---

## 6.2 `data/satellite`

职责：

- Himawari 通道元数据
- 输入时间帧规划
- 双尺度裁剪几何
- 图像读写适配器

不负责：

- 标签质量判断
- 样本 split 逻辑

---

## 6.3 `data/build_dataset`

职责：

- `storm_manifest` schema 校验
- `image_cube` 结构校验
- `sample_index` 构建
- split 泄漏检查
- 数据版本落地

这是数据线程唯一的正式产物出口。

---

## 6.4 `datasets`

职责：

- 将冻结版 `sample_index` 和 `image_cube` 封装为训练接口
- 为 Lightning DataModule 提供样本访问方式

原则：

- 不在这里偷偷修正标签
- 不在这里临时改 split
- 不在这里隐式屏蔽坏样本

---

## 6.5 `utils`

职责：

- 路径发现
- 版本识别
- 实验登记
- 共享文件命名约定

要求：

- 所有训练和评估脚本只能通过统一路径工具读取数据根目录
- 不允许在脚本中写死共享盘路径

---

## 7. 多级模型实现路线

## 7.1 Level 0：业务基线

必须先实现：

- `Persistence`
- `Linear Trend`

作用：

- 建立最低参照
- 验证评估链路
- 给后续深度学习模型提供 skill score 参考

---

## 7.2 Level 1：单帧 CNN

输入：

- `t0` 时刻单帧多通道图像

输出：

- 多时效 `R34`

目标：

- 验证图像信息是否可学
- 跑通 Lightning 训练闭环
- 验证指标、日志、checkpoint、评估输出是否统一

---

## 7.3 Level 2：时序单尺度模型

输入：

- 过去 6 小时图像序列
- 单一尺度

目标：

- 验证时序信息是否有效
- 检验序列建模价值

---

## 7.4 Level 3：双尺度时序模型

输入：

- `inner` 图像序列
- `outer` 图像序列

目标：

- 建立首个论文级主模型候选
- 验证外核结构是否带来增益

默认设置：

- 编码器共享权重开启

---

## 7.5 Level 4：双尺度 + 多任务 + 不确定性

在 Level 3 上加入：

- `VMAX` 辅助任务
- `P10/P50/P90` 分位数输出

目标：

- 提升业务解释性
- 做区间预测和覆盖率分析

---

## 7.6 模型统一接口

所有模型统一输入：

```text
batch = {
  inner_images,
  outer_images,
  metadata,
  targets
}
```

统一输出：

- `pred_r34[horizon]`
- 可选 `pred_vmax`
- 可选 `pred_quantiles[horizon]`

不允许不同模型定义彼此不兼容的输出结构。

---

## 8. 损失函数与训练策略

## 8.1 默认损失函数

### Level 1-3
- `Huber Loss`

### Level 4
- `Huber Loss`
- `VMAX auxiliary loss`
- `Pinball Loss`

`log1p(R34)` 作为可配置选项保留，但不作为首版默认。

---

## 8.2 Lightning 训练规则

训练入口统一使用：

- Lightning CLI 或等价配置加载方式

固定训练规则：

- 单节点多卡 DDP
- 显式 `seed`
- 固定 `precision`
- 固定 `gradient_clip`
- 固定 `accumulate_grad_batches`
- 固定 early stopping 规则

保存策略：

- 保存 best checkpoint
- 保存 last checkpoint

---

## 8.3 SLURM 作业组织

作业固定分为四类：

1. 数据构建作业
2. 基线训练作业
3. 主模型训练作业
4. 评估作业

要求：

- 一个作业只负责一个主产物
- 评估作业只依赖 checkpoint 和冻结数据
- 训练作业不得隐式改写中间数据资产

正式训练仅在 `sample_index_v1` 冻结后启动。

---

## 9. 测试与质量保障

## 9.1 单元测试

优先覆盖以下模块：

- JTWC 列标准化
- IBTrACS crosswalk
- Himawari 帧调度
- 裁剪窗口几何
- target 列命名
- split 泄漏检查

---

## 9.2 数据 smoke test

使用极小样本验证：

- 1 个风暴
- 2 个通道
- 2 个目标时效

检查：

- `storm_manifest`
- `image_cube`
- `sample_index`

是否能按 schema 正确生成。

---

## 9.3 训练 smoke test

在 tiny subset 上依次跑：

- `Persistence`
- `Linear Trend`
- `Single-frame CNN`

验证：

- 日志输出
- checkpoint 保存
- 指标计算
- 评估脚本联通

---

## 9.4 集成测试

从冻结版 `sample_index` 构造 Dataset/DataModule，执行：

- 1 个 epoch 训练
- 1 次完整评估

要求：

- 训练输出可被统一评估脚本直接消费
- 不需要手动改字段或中间格式

---

## 9.5 回归测试

每次升级：

- 数据版本
- baseline 实现
- 模型结构
- 评估脚本

都必须回归比较：

- `baseline_suite_v1`

任何非预期变化都必须记录在实验登记中。

---

## 10. 评估体系与报告产物

## 10.1 固定评估指标

逐时效指标：

- `MAE`
- `RMSE`
- `Bias`
- `Corr`

相对业务基线：

- 相对 Persistence 的 skill

分组评估维度：

- `size_regime`
- `trend_regime`
- `day_night`
- `coast_regime`

Level 4 额外输出：

- `pinball`
- `coverage_p10_p90`

---

## 10.2 固定报告产物

每个正式 run 必须能导出：

- `result_table.csv`
- `grouped_metrics.csv`
- `case_study_list.csv`
- `run_summary.md`

原则：

- 论文和汇报只引用冻结报告
- 不直接从原始训练日志手工抄结果

---

## 10.3 个例分析

主模型稳定后至少覆盖 3 类场景：

- 风圈扩张
- 风圈收缩
- 结构快速重组

要求：

- 个例清单版本化
- 图表来源可追溯
- 图像、标签、预测结果一一对应

---

## 11. 分阶段实施顺序

## Phase A：基础设施和数据合同

完成内容：

- cluster 配置
- CLI 空壳
- `manifest/image_cube/sample_index` schema 文档
- 路径与版本规则固化

验收标准：

- 配置可加载
- 路径可发现
- contract 测试通过

---

## Phase B：数据下载与 manifest

完成内容：

- JTWC/IBTrACS 清洗
- Himawari 下载清单
- 原始数据状态表
- `storm_manifest_v1`

验收标准：

- 年份覆盖完整
- 关键字段齐全
- 异常值和缺失报告齐全

状态同步：
`storm_manifest_v1` 已于 `2026-03-26` 形成冻结候选；当前 Phase B 剩余未完成项主要在 Himawari / 线程 `2`，不在 T1。

---

## Phase C：图像裁剪与样本索引

完成内容：

- `image_cube_v1`
- `sample_index_v1`
- 数据分布与泄漏检查报告

验收标准：

- 无 split 泄漏
- 样本统计完整
- 随机抽查图像与标签对齐正确

---

## Phase D：基线与训练链路

完成内容：

- Level 0
- Level 1
- Lightning 训练闭环

验收标准：

- 作业可稳定提交
- 结果可自动汇总
- 单帧 CNN 稳定收敛

---

## Phase E：多级主模型

完成内容：

- Level 2
- Level 3
- Level 4

验收标准：

- Level 3 相比 Level 1 在主要时效稳定提升
- Level 4 能输出可解释的不确定性结果

---

## Phase F：评估与发布准备

完成内容：

- 主结果表
- 分组表
- 个例材料
- run summary

验收标准：

- 所有结果可由冻结版本重现
- 论文线程无需再追问结果来源

---

## 12. 风险点与工程对策

## 12.1 数据风险

- 原始卫星数据下载不完整
- R34 标签噪声大
- 个别风暴图像缺帧

对策：

- 先生成下载清单和失败报告
- 保留质量标记字段
- 在样本索引阶段显式记录缺测情况

---

## 12.2 训练风险

- 共享盘 I/O 成为瓶颈
- 模型输出格式不统一
- 训练和评估脚本耦合过深

对策：

- 共享盘作为权威源，必要时后续单独引入缓存层
- 从第一天固定统一输出接口
- 训练与评估解耦

---

## 12.3 项目管理风险

- 数据版本和实验版本混乱
- 不同线程各自维护一套结果表
- 个例图和论文图无法追溯来源

对策：

- 强制版本命名
- 统一实验登记
- 统一报告导出

---

## 13. 默认假设

- 第一轮工程实现只做 `r34_mean`
- 不引入四象限 R34 作为主任务
- 不引入 ERA5、SST、可见光和其他环境场
- 共享盘是唯一权威数据源
- Lightning 训练先做单节点多卡
- 第一阶段优先做“数据资产冻结 + 基线跑通”
