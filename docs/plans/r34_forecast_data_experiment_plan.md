# R34 预报项目：数据与实验实施清单

## 1. 文档目标

这份文档用于指导项目的工程落地、数据准备、实验推进和阶段验收。默认研究范围如下：

- 海盆：西北太平洋
- 输入：仅使用卫星图像，多通道
- 标签：JTWC R34
- 主任务：`R34_mean` 的 `0/6/12/18/24h` 预报
- 算力：2-4 张 GPU
- 论文方向：遥感/气象应用型

---

## 2. 项目阶段总览

| 阶段 | 时间建议 | 核心任务 | 阶段产出 |
| --- | --- | --- | --- |
| A. 任务冻结 | 2 周 | 文献梳理、任务定义、评价指标确定 | 问题定义文档、文献表 |
| B. 数据流水线 | 4-6 周 | 标签清洗、图像裁剪、样本索引、EDA | `storm_manifest`、`image_cube`、`sample_index` |
| C. 基线实验 | 2-3 周 | Persistence、Linear Trend、Single-frame CNN | 基线结果表、误差分析 |
| D. 主模型训练 | 4-6 周 | 时序模型、双尺度模型、多任务模型 | 主模型结果、消融初版 |
| E. 深度分析 | 3-4 周 | 消融、可解释性、个例分析 | 可解释性图、案例库 |
| F. 收尾固化 | 1-2 周 | 复现实验、整理配置、导出结果 | 最终结果包、实验说明 |

---

## 3. 数据方案

## 3.1 标签数据

### 主标签来源
- 使用 `JTWC Best Track`
- 时间范围默认 `2016-2024`
- 主标签先使用：
  - `r34_mean = (NE + SE + SW + NW) / 4`

### 备用与辅助资料
- `IBTrACS`
  - 用于交叉核验风暴编号、轨迹和生命周期
  - 不作为首篇论文主标签标准

### 标签清洗要求
- 仅保留 tropical/subtropical 阶段
- 删除缺失 R34 的时次
- 统一时间格式与时区
- 检查异常值：
  - 负值
  - 非法突跳
  - 四象限明显不合理组合
- 建立质量标记字段：
  - `has_valid_r34`
  - `is_interp_center`
  - `is_edge_case`
  - `is_land_interaction`

---

## 3.2 卫星图像数据

### 主卫星
- `Himawari-8/9 AHI`

### 首版建议通道
- `B08` 6.2 µm
- `B09` 6.9 µm
- `B10` 7.3 µm
- `B11` 8.6 µm
- `B13` 10.4 µm
- `B15` 12.4 µm

### 通道使用原则
- 先仅使用全天候稳定的红外/水汽通道
- 可见光通道不进入首版主模型
- 后续可做附加实验：
  - 加入白天可见光
  - 做白天样本子集测试

### 图像时间采样
- 从 `t0-6h` 到 `t0`
- 每 1 小时取 1 帧
- 共 7 帧

### 裁剪策略
- 双尺度裁剪：
  - `inner`：内核结构
  - `outer`：外围雨带与云盾
- 中心定位采用 best-track 插值位置
- 裁剪后需要检查：
  - 台风主体是否在视场内
  - 外围环流是否被明显截断
  - 多通道尺寸是否一致

---

## 4. 数据产物与目录建议

## 4.1 核心中间产物

### `storm_manifest.parquet`
字段建议：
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

若后续需要 `storm_type`、`land_flag`、`quality_flag` 等字段，应作为未来扩展项单独评估，不应继续写作当前冻结 schema。

### `image_cube.zarr`
维度建议：
- `storm_id`
- `time`
- `scale`
- `channel`
- `height`
- `width`

### `sample_index.parquet`
字段建议：
- `sample_id`
- `storm_id`
- `t0`
- `input_times`
- `target_taus`
- `target_r34_0h`
- `target_r34_6h`
- `target_r34_12h`
- `target_r34_18h`
- `target_r34_24h`
- `target_vmax`
- `split`
- `quality_flag`

---

## 4.2 目录建议

```text
data/
  raw/
    jtwc/
    ibtracs/
    himawari/
  interim/
    storm_manifest/
    image_cube/
    sample_index/
  processed/
    train/
    val/
    test/

experiments/
  configs/
  logs/
  checkpoints/
  reports/

notebooks/
  eda/
  case_studies/
```

---

## 5. EDA 与质控清单

## 5.1 必做分布分析

- [ ] 统计总样本数、风暴数、年份分布
- [ ] 绘制 `R34_mean` 直方图与箱线图
- [ ] 检查不同强度等级下的 `R34` 分布
- [ ] 检查增强/减弱阶段的 `R34` 变化
- [ ] 检查不同生命周期阶段的样本占比
- [ ] 检查昼夜样本比例
- [ ] 检查近岸/远海样本差异

## 5.2 必做质量检查

- [ ] 时间对齐检查
- [ ] 中心插值检查
- [ ] 图像裁剪边界检查
- [ ] 多通道有效像元检查
- [ ] 风暴级划分泄漏检查
- [ ] 极端值与异常跳变检查

## 5.3 EDA 输出物

- `dataset_summary.md`
- `eda_distribution_report.md`
- `sample_qc_examples.md`

---

## 6. 数据集划分策略

### 默认划分
- `2016-2021`：训练集
- `2022`：验证集
- `2023-2024`：测试集

### 划分原则
- 必须按风暴划分，禁止帧级随机划分
- 同一风暴不得出现在多个子集中
- 验证集与测试集应尽量覆盖不同年份和不同强度范围

### 必做验证
- [ ] train/val/test 风暴编号不重叠
- [ ] 各子集 R34 分布差异在可接受范围内
- [ ] 各子集年份分布清晰记录

---

## 7. 基线实验设计

## 7.1 业务基线

### Baseline 1: Persistence
- 预测未来各时效 `R34(t0+tau) = R34(t0)`

### Baseline 2: Linear Trend
- 使用前几个时次的 R34 做线性外推

### 验收要求
- [ ] 输出每个时效的 MAE/RMSE/Bias
- [ ] 输出与风圈尺度相关的分组误差
- [ ] 作为全部深度学习模型的统一参照

---

## 7.2 深度学习基线

### Baseline 3: Single-frame CNN
- 输入仅 `t0` 图像
- 输出多时效 `R34`

### Baseline 4: 时序单尺度模型
- 输入 `7` 帧图像序列
- 单一空间尺度
- 验证“时序信息是否有效”

### Baseline 5: 时序双尺度模型
- 加入 `inner/outer` 双尺度输入
- 验证“外围结构是否有效”

---

## 8. 主模型实施路线

## 8.1 模型结构

### 输入
- `X_inner ∈ R[T,C,H,W]`
- `X_outer ∈ R[T,C,H,W]`

### 编码器
- 共享或部分共享 `2D CNN encoder`

### 时序模块
- 推荐优先顺序：
  1. Temporal Convolution
  2. ConvLSTM
  3. Temporal Transformer

### 预测头
- 多时效回归头
- 联合输出：
  - `R34_0/6/12/18/24h`
  - `VMAX`
  - 可选 `P10/P50/P90`

---

## 8.2 损失函数建议

- 主损失：
  - `Huber Loss` 或 `Pinball Loss`
- 若标签长尾明显：
  - 对 `R34` 使用 `log1p`
- 辅助任务损失：
  - `VMAX regression loss`
- 输出约束：
  - 非负

---

## 8.3 数据增强建议

可使用：
- 小范围平移
- 轻微缩放
- 随机遮挡
- 通道噪声扰动

首版不建议：
- 任意翻转
- 任意旋转

---

## 9. 消融实验清单

必须完成以下消融：

- [ ] 去掉时序模块，只保留单帧
- [ ] 去掉 outer scale，只保留 inner scale
- [ ] 去掉水汽通道
- [ ] 去掉辅助 `VMAX` 任务
- [ ] 去掉不确定性输出
- [ ] 比较不同输入窗口长度：`6h` vs `12h`（结果允许作为扩展）

建议额外实验：
- [ ] 比较 `Huber` 与 `Pinball`
- [ ] 比较 `原始 R34` 与 `log1p(R34)`
- [ ] 比较共享编码器与双编码器

---

## 10. 评价指标与验收标准

## 10.1 主指标
- `MAE`
- `RMSE`
- `Bias`
- `Correlation`
- 相对 Persistence 的 `Skill Score`

## 10.2 不确定性指标
- `Pinball Loss`
- `CRPS`
- `P10-P90` 区间覆盖率

## 10.3 分组评估
- [ ] 小/中/大风圈
- [ ] 增强/减弱阶段
- [ ] 白天/夜间
- [ ] 近岸/远海
- [ ] 不同强度等级

## 10.4 阶段通过标准

### 数据阶段通过
- 样本对齐正确
- 划分无泄漏
- EDA 与 QC 完整

### 基线阶段通过
- 深度学习基线至少优于 Persistence 的部分时效
- 单帧模型结果稳定可复现

### 论文阶段通过
- `12-24h` 时效显著优于 Persistence
- 双尺度与时序消融均能证明有效
- 至少 3-5 个典型个例支持主结论

---

## 11. 实验记录要求

每次实验至少记录：

- 实验编号
- 数据版本
- 样本划分版本
- 模型结构
- 输入通道
- 输入窗口长度
- 损失函数
- 超参数
- 训练轮次
- 最佳 checkpoint
- val/test 指标
- 异常现象与备注

建议输出文件：
- `experiments/experiment_registry.csv`
- `experiments/result_table.csv`
- `experiments/failure_cases.md`

---

## 12. 风险与备选路径

## 12.1 高风险点
- R34 标签噪声偏大
- 外围结构裁剪不完整
- 极端大风圈样本不足
- 纯图像输入对 24h 时效上限有限

## 12.2 备选增强顺序
1. 延长输入序列到过去 `12-24h`
2. 加入当前分析强度作为辅助输入
3. 从 `R34_mean` 扩展到四象限 `R34`
4. 引入环境场做多模态扩展

---

## 13. 里程碑验收清单

- [ ] 完成文献与任务冻结
- [ ] 完成 JTWC 与 Himawari 数据清洗（其中 JTWC/T1 已于 `2026-03-26` 完成；当前未完成部分在 Himawari/T2）
- [ ] 完成样本索引与数据集划分
- [ ] 完成所有基线实验
- [ ] 完成主模型与消融
- [ ] 完成可解释性分析
- [ ] 完成典型案例库
- [ ] 完成最终结果表与图表导出
