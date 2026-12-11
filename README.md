# Quercetin–ICH–Ferroptosis Computational Study: Analysis Scripts & MD Workflow

Reproducibility repository for the computational study **"Quercetin alleviates
intracerebral hemorrhage–related ferroptosis via the TFR1/SLC7A11/GPX4 axis:
molecular docking and molecular dynamics simulations"** (manuscript:
`槲皮素ICH铁死亡计算论文初稿_Antioxidants版--文献更新_20261211+1.docx`).

This repository contains all analysis scripts and the complete molecular
dynamics (MD) workflow. Companion raw data are archived in Zenodo (DOI
placeholder: `[ZENODO_DOI_TO_BE_INSERTED]`).

## Repository structure

```
github_repo/
├── scripts/            # 分析脚本（Python）
│   ├── build_docking_package.py    # 对接结果交付包构建
│   ├── build_md_package.py         # MD 交付包构建
│   ├── check_elem.py               # 元素/电荷检查
│   ├── make_manuscript.py          # 论文手稿生成脚本
│   ├── make_cover_letter.py        # 投稿 Cover Letter 生成
│   ├── verify_refs.py / find_dois.py / fix_ref_doi.py / pubmed_check.py   # 文献 DOI 核验
│   ├── sasa_*.py                   # SASA 计算与汇总
│   ├── stream_dist_final.py / stream_dist3.py / slc7a11_dist.py / summarize_dist.py / verify_slc.py   # 配体–口袋距离分析
│   ├── redraw_fig4.py              # 图 4 重绘
│   └── MD数据分析与缺口补充评估报告.py   # MD 数据缺口评估报告生成
├── workflow/           # GROMACS MD 完整工作流
│   ├── mdp/              # 三体系（KEAP1 / SLC7A11 / TFR1）EM、NVT、NPT、PROD 参数文件
│   ├── slurm/            # HPC SLURM 作业脚本
│   ├── membrane_setup/   # 膜体系构建脚本（SLC7A11，POPC 双分子层）
│   ├── postprocessing/   # 后处理脚本
│   ├── docs/             # 方法学文档（收敛判据、方法学表述等）
│   ├── plot_md_figures.py# MD 图绘制脚本
│   └── README.md
└── figures/            # 论文插图原图（Fig1–Fig6）
```

## Software requirements

- **AutoDock Vina 1.2.5**（对接）
- **PDB2PQR / Meeko**（受体与配体 PDBQT 准备）
- **GROMACS**（MD 模拟；三体系：KEAP1 可溶体系、SLC7A11 POPC 膜体系、
  TFR1 可溶同源二聚体）
- **Python 3 + pandas / numpy / matplotlib / python-docx**（分析与绘图）
- **MMPBSA**（结合自由能计算，见 `mmpbsa.in`）

## Reproducing the MD analysis

1. MD 原始轨迹（`.xtc/.edr/.tpr/.log`）体量较大，未随仓库上传，可向通讯作者索取；
2. 分析结果 CSV（RMSD、RMSF、SASA、回旋半径、氢键占据、PCA、配体–口袋距离、
   MMGBSA 汇总）见 Zenodo 归档的 `md_analysis/<SYSTEM>/analysis/data/`；
3. 使用 `scripts/` 下的脚本对 CSV 重新汇总与绘图即可复现论文图 4–图 6。

## References

- Data archive: Zenodo, DOI `[ZENODO_DOI_TO_BE_INSERTED]`
- Manuscript version: `...--文献更新_20261211+1.docx`
