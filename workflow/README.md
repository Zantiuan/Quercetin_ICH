# Quercetin–KEAP1 / SLC7A11 / TFR1 分子动力学（MD）计算工作包

本包为"槲皮素靶向 KEAP1（可溶性）、SLC7A11（跨膜转运蛋白）与 TFR1（胞外域同源二聚体）"
体系的 GROMACS MD 计算全流程脚本与文档，供 HPC 集群直接执行。

## 体系与模拟设置

| 体系 | 受体 | 类型 | 生产模拟时长 |
| --- | --- | --- | --- |
| ① Quercetin + KEAP1 | PDB 7K2N, chain A（Kelch 结构域） | 可溶性 | 50 ns |
| ② Quercetin + SLC7A11 | PDB 7P9U, chain B（跨膜转运蛋白） | POPC 膜体系 | 100 ns |
| ③ Quercetin + TFR1 | PDB 1CX8，chains A+B（胞外域同源二聚体） | 可溶性 | 10 ns（预模拟 pilot，可延长至 50 ns） |

**统一力场与参数**：蛋白 AMBER99SB-ILDN，配体 quercetin 用 GAFF2，水 TIP3P，
离子浓度 0.15 M NaCl，300 K，Parrinello-Rahman 压浴（膜体系为半各向异性 semiisotropic），
LINCS 约束氢键，时间步长 2 fs，PME 静电，截断 1.0 nm。

**模拟流程（平衡阶段与生产模拟阶段严格分开）**：
能量最小化（steepest descent）→ NVT 平衡 200 ps（约束蛋白重原子）→
NPT 平衡 200 ps（约束蛋白重原子）→ 无约束生产模拟。

> 注：此前完成的 200 ps 短模拟定位为 pre-equilibration test（预平衡测试），
> 不用于任何定量分析；论文指标仅基于本包的长时程生产模拟轨迹。

## 目录结构

```
md_workflow/
├── README.md                      # 本说明
├── mdp/                          # 全部 mdp 参数文件（3 体系 × 4 阶段）
│   ├── KEAP1_EM.mdp              #   能量最小化（平衡阶段）
│   ├── KEAP1_NVT.mdp             #   NVT 平衡 200 ps（平衡阶段）
│   ├── KEAP1_NPT.mdp             #   NPT 平衡 200 ps（平衡阶段）
│   ├── KEAP1_PROD.mdp            #   生产模拟 50 ns（生产阶段）
│   ├── SLC7A11_EM.mdp
│   ├── SLC7A11_NVT.mdp
│   ├── SLC7A11_NPT.mdp           #   半各向异性压力耦合（平衡阶段）
│   ├── SLC7A11_PROD.mdp          #   生产模拟 100 ns（生产阶段）
│   ├── TFR1_EM.mdp               #   TFR1（可溶性二聚体，同 KEAP1 路线）
│   ├── TFR1_NVT.mdp
│   ├── TFR1_NPT.mdp
│   └── TFR1_PROD.mdp             #   预模拟 10 ns（pilot，可延长至 50 ns）
├── membrane_setup/
│   └── build_slc7a11_membrane.sh # SLC7A11 POPC 膜体系搭建脚本（gmx membrane）
├── slurm/                        # HPC GPU 提交脚本
│   ├── keAP1_md.slurm
│   ├── slc7a11_md.slurm
│   └── tfr1_md.slurm
├── postprocessing/
│   └── postprocess_md.sh         # 轨迹后处理全套 gmx 命令
├── plot_md_figures.py            # Python 绘图脚本（读取 xvg，SCI 风格）
└── docs/                         # 文字材料
    ├── convergence_criteria.md   # 收敛判定标准（稳定/延长/配体跑出口袋处理）
    ├── methods_MD_IJMS.md        # 论文 Materials and methods MD 英文描述
    ├── figure_caption_MD.md      # 配套 Figure caption
    └── preequilibration_wording.md # 200 ps 预平衡的文中措辞说明
```

## 环境要求

- GROMACS 2021.5 或更高版本（建议 CUDA 构建，GPU 加速）
- Slurm 作业调度系统
- Python 3 + matplotlib（仅绘图步骤需要，`pip install matplotlib numpy`）

## 使用步骤

### 第 1 步：上传并解压

将本 ZIP 上传至集群工作目录并解压，例如：

```bash
mkdir -p ~/quercetin_md && cd ~/quercetin_md
unzip Quercetin_MD_HPC_package.zip
cd md_workflow
```

### 第 2 步：体系准备（三体系通用）

1. **蛋白准备**：从 PDB 提取目标结构（KEAP1: 7K2N chain A；SLC7A11: 7P9U chain B；
   TFR1: 1CX8 胞外域同源二聚体，chains A+B，需去除 NAG 糖基），
   用 `gmx pdb2gmx` 加氢并赋 amber99sb-ildn 力场；
2. **配体参数化**：用 acpype 对 quercetin 做 GAFF2 参数化，生成 `lig.itp` 与坐标；
3. **组装拓扑**：将配体合并进 `topol.top`（`[molecules]` 中加入 LIG），并加入：

   ```
   #ifdef POSRES
   #include "posrestr.itp"
   #endif
   ```

4. **SLC7A11 膜体系**：蛋白必须沿 z 轴（膜法向）取向（建议用 PPM/OPM 预测跨膜取向），
   然后运行膜搭建脚本：

   ```bash
   bash membrane_setup/build_slc7a11_membrane.sh
   ```

   脚本将依次完成：`gmx membrane` 构建 POPC 双层并插入蛋白 → 加溶剂 → 加 0.15 M NaCl →
   生成 `posrestr.itp`（蛋白重原子约束）。

### 第 3 步：提交模拟

在每个体系的工作目录中准备好 `topol.top` 与初始结构后，提交 Slurm 作业：

```bash
sbatch slurm/keAP1_md.slurm      # 体系①：EM → NVT → NPT → 50 ns 生产模拟
sbatch slurm/slc7a11_md.slurm    # 体系②：EM → NVT → NPT → 100 ns 生产模拟
sbatch slurm/tfr1_md.slurm       # 体系③：EM → NVT → NPT → 10 ns 预模拟（pilot）
```

脚本按阶段顺序执行，带检查点（`-cpt`）可断点续跑。若集群的 GROMACS 模块名、
分区名不同，请相应修改脚本开头的 `module load` 与 `#SBATCH --partition`。

**提交前请核对**：
- 生产模拟的 grompp 输入取自 NPT 平衡（`-c NPT.gro -t NPT.cpt`），与 200 ps 预平衡测试无关；
- 膜体系 NPT/生产模拟需要上下叶压力参考组（`leaflet.ndx`），见 slurm 脚本内说明；
- 若体系已完成某阶段，脚本会自动跳过（检查对应 `.cpt` 文件是否存在）。

### 第 4 步：轨迹后处理

生产模拟完成后（产物 `*_PROD.xtc`），执行：

```bash
bash postprocessing/postprocess_md.sh KEAP1
bash postprocessing/postprocess_md.sh SLC7A11
bash postprocessing/postprocess_md.sh TFR1
```

输出（均为 xvg 格式）：
- `rmsd_backbone_*.xvg`：蛋白主链 RMSD
- `rmsd_ligand_*.xvg`：配体 RMSD
- `rmsf_*.xvg`：残基均方根涨落
- `rg_*.xvg`：回转半径
- `hbond_occ_*.xvg`：蛋白-配体氢键占有率
- `lig_pocket_dist_*.xvg`：配体-口袋中心距离时间序列

**注意**：后处理需在索引文件（`index_*.ndx`）中包含 Backbone / LIG / Pocket 三个组，
首次运行请按脚本内注释用 `gmx make_ndx` 交互式创建。所有分析基于生产模拟轨迹，
不使用平衡阶段轨迹。

### 第 5 步：绘图

将后处理得到的 xvg 集中到一个目录，运行：

```bash
python plot_md_figures.py <xvg所在目录>
```

脚本按文件名自动识别体系（KEAP1 / SLC7A11 / TFR1）并配色，输出：
- `fig_md_convergence_<体系>.png`：RMSD / Rg / 配体-口袋距离
- `fig_md_dynamics_<体系>.png`：RMSF / 氢键占有率 / 距离分布直方图

## 文字材料

- `docs/methods_MD_IJMS.md`：适配 IJMS 的 Materials and methods MD 段落（英文）；
- `docs/figure_caption_MD.md`：配套 Figure caption（两套方案）；
- `docs/convergence_criteria.md`：收敛判定标准、延长模拟条件、配体跑出口袋的处理；
- `docs/preequilibration_wording.md`：200 ps 原始模拟作为 pre-equilibration test 的措辞。

## 备注

- 本包仅含脚本、参数与文字，不含任何模拟结果；请以实际运行输出为准。
- 平衡阶段（EM/NVT/NPT）与生产模拟阶段严格分开，论文结论仅基于生产模拟。
