# MD 分析图注（Figure caption）

以下图注适配 IJMS 风格，覆盖 MD 收敛分析常用面板。请按实际出图面板与体系名称调整后使用。

---

## 方案 A：两体系并列的综合收敛图（推荐，对应 plot_md_figures.py 默认输出）

**Figure X. Convergence and dynamic stability of the quercetin–target complexes in long-timescale molecular dynamics simulations.** (A, C) Time evolution of the backbone root-mean-square deviation (RMSD) of KEAP1 (A) and SLC7A11 (C) during the 50 ns and 100 ns unrestrained production simulations, respectively. (B, D) Time evolution of the ligand RMSD relative to the docked pose for the quercetin–KEAP1 (B) and quercetin–SLC7A11 (D) complexes. (E, F) Root-mean-square fluctuation (RMSF) per residue of KEAP1 (E) and SLC7A11 (F); the residues constituting the docking pocket are highlighted. (G, H) Time evolution of the radius of gyration (Rg) of the protein (G: KEAP1; H: SLC7A11). (I, J) Time evolution of the distance between the quercetin centroid and the pocket center defined by the docking contact residues for the KEAP1 (I) and SLC7A11 (J) systems. All metrics were computed from the unrestrained production trajectories (50 ns for KEAP1; 100 ns for SLC7A11); the 200 ps equilibration stages (EM, NVT, NPT) were excluded from the analysis.

---

## 方案 B：按指标分图的图注（若拆成多张图）

**Figure X. RMSD and RMSF analyses of the quercetin–target complexes.** (A, B) Time evolution of the backbone RMSD of KEAP1 (A) and SLC7A11 (B) during the unrestrained production simulations (50 ns and 100 ns, respectively). (C, D) Time evolution of the ligand RMSD of quercetin bound to KEAP1 (C) and SLC7A11 (D). (E, F) Per-residue RMSF of KEAP1 (E) and SLC7A11 (F); residues involved in the docking pocket are indicated. The shaded region denotes the latter 20% of each trajectory, over which the plateau values were quantified.

**Figure X. Hydrogen-bond occupancy and ligand–pocket spatial stability.** (A, B) Occupancy (%) of the representative protein–ligand hydrogen bonds identified by molecular docking during the production simulations of the quercetin–KEAP1 (A) and quercetin–SLC7A11 (B) complexes. (C, D) Time evolution of the distance between the quercetin centroid and the pocket center for KEAP1 (C) and SLC7A11 (D). (E, F) Distribution of the ligand–pocket center distance for the KEAP1 (E) and SLC7A11 (F) systems. All analyses were performed on the unrestrained production trajectories.

**Figure X. Compactness of the quercetin–target complexes.** Time evolution of the radius of gyration (Rg) of the protein backbone during the unrestrained production simulations of the quercetin–KEAP1 (50 ns) and quercetin–SLC7A11 (100 ns) complexes, indicating stable compaction of both systems over the production period.

---

## 使用注意

1. 面板编号（A/B/C…）与实际图序对应调整；
2. 若某体系延长了模拟，请同步更新时长描述（如 "extended to 150 ns"）；
3. "pocket center defined by the docking contact residues" 与后处理脚本中 Pocket 组的定义保持一致；
4. 图注中务必保留"unrestrained production trajectories"与"200 ps equilibration stages excluded"的表述，与 Methods 措辞呼应，避免审稿人质疑轨迹来源。
