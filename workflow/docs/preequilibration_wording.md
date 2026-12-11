# 200 ps 原始模拟的文中措辞（pre-equilibration test 定位）

## 定位原则

- 200 ps 原始模拟**不是**正式生产模拟，定位为 **pre-equilibration test（预平衡测试）**：用于检验体系搭建、力场/配体参数化、初始对接姿态是否合理，以及平衡流程能否正常收敛；
- 论文中**不把 200 ps 结果作为任何结合稳定性或收敛性结论的依据**；所有量化指标（RMSD、RMSF、Rg、氢键占有率、配体-口袋距离）均来自 50 ns / 100 ns 无约束生产模拟；
- 这样定位可避免审稿人质疑"模拟时长不足"，同时如实说明既有 200 ps 工作的性质，不隐瞒、不拔高。

## 推荐英文措辞

### 1. Methods 中（一次性说明，推荐用这句）

> An initial 200 ps test simulation of each system was additionally performed prior to the production runs as a pre-equilibration check of system preparation, force-field assignment, and the initial ligand pose; this test run was not used for any quantitative analysis, and all reported metrics were derived exclusively from the unrestrained production trajectories.

### 2. Results / Discussion 中（如被问及时补充，或主动说明）

> To ensure the robustness of the production simulations, a 200 ps pilot simulation was carried out for each system beforehand as a pre-equilibration test. The pilot runs confirmed that the systems, force-field parameters, and docking-derived starting poses were properly prepared, and they were therefore excluded from the quantitative analyses, which were based solely on the unrestrained 50 ns (KEAP1) and 100 ns (SLC7A11) production trajectories.

### 3. 更简洁版（字数受限时）

> Prior to the production simulations, 200 ps pre-equilibration test runs were performed to validate the system setup and initial ligand poses; all reported analyses were based exclusively on the subsequent unrestrained production trajectories.

## 中文对照（供内部核对，不直接入英文稿）

> 在正式生产模拟之前，对每个体系额外进行了 200 ps 的预平衡测试，用于检验体系搭建、力场参数与初始配体对接姿态的合理性；该测试不用于任何定量分析，文中报告的所有指标均仅来自无约束的生产模拟轨迹。

## 避免的表述（易被审稿人抓住）

| 避免的表述 | 问题 |
| --- | --- |
| "200 ps MD simulations demonstrated stable binding..." | 时长不足以支撑结合稳定性结论，易被质疑 |
| "The systems were equilibrated for 200 ps and then simulated for 50/100 ns." | 易让审稿人误以为 200 ps 是正式平衡的一部分并参与分析 |
| 不提 200 ps，直接只写 50/100 ns | 若审稿人或补充材料追溯到原始 200 ps 结果，会造成不一致，反而被动 |
| "200 ps pre-equilibration and 50 ns production were both used for analysis." | 混淆预平衡与生产模拟，违反两者分开的原则 |

## 与收敛判定的关系

- 收敛判定（见 `convergence_criteria.md`）**仅基于生产模拟**；200 ps 预平衡若发现问题（如体系搭建错误、配体姿态明显不合理），应修正后**重新跑完整平衡 + 生产模拟**，而非在 200 ps 基础上续算生产模拟；
- 生产模拟的 grompp 输入（`-c`、`-t`、`-e`）均取自 NPT 平衡（200 ps 正式平衡流程的第三阶段），与 200 ps 预平衡测试无关。
