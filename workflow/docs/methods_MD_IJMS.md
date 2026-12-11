# Materials and methods — MD simulation section（适配 IJMS）

以下为可直接嵌入论文 "Materials and methods" 的英文标准描述，按 IJMS 分子对接 + MD 稿件的常见范式撰写。请根据实际软件版本、计算资源与体系细节微调后使用。

---

## 主段落（Molecular dynamics simulations）

**Molecular dynamics (MD) simulations.** All-atom MD simulations were performed with GROMACS 2021.5 using the AMBER99SB-ILDN force field for the proteins and the general Amber force field 2 (GAFF2) with partial charges derived from the RESP/BCC method for quercetin. Solvent was explicitly represented with the TIP3P water model, and the systems were neutralized and supplemented with 0.15 M NaCl to mimic physiological ionic strength. Hydrogen bonds were constrained with the LINCS algorithm, allowing a time step of 2 fs. Electrostatic interactions were treated with the particle mesh Ewald (PME) method with a real-space cutoff of 1.0 nm, and the same cutoff was applied to van der Waals interactions.

Each system was subjected to a standard equilibration protocol consisting of three consecutive stages. First, the energy of each solvated system was minimized by the steepest-descent algorithm until the maximum force was below the convergence criterion. Second, a 200 ps NVT equilibration was carried out at 300 K with the temperature controlled by the v-rescale thermostat, during which the heavy atoms of the protein were positionally restrained (force constant of 1000 kJ mol⁻¹ nm⁻²) to allow the solvent and side chains to relax around the docked ligand pose. Third, a 200 ps NPT equilibration was performed at 300 K and 1 bar to equilibrate the system density, with the protein heavy atoms still restrained. For the soluble KEAP1–quercetin complex, isotropic pressure coupling was applied, whereas the transmembrane SLC7A11–quercetin complex embedded in a POPC bilayer was simulated with semiisotropic pressure coupling (Parrinello–Rahman barostat), in which the in-plane and out-of-plane pressures were controlled independently to maintain the membrane area and thickness.

Following equilibration, production MD simulations were run without any positional restraints: a 50 ns trajectory for the KEAP1–quercetin complex and a 100 ns trajectory for the SLC7A11–quercetin membrane system, both at 300 K. Trajectories were analyzed with GROMACS utilities: the root-mean-square deviation (RMSD) of the protein backbone and of the ligand, the root-mean-square fluctuation (RMSF) per residue, the radius of gyration (Rg), the occupancy of protein–ligand hydrogen bonds, and the time evolution of the distance between the ligand centroid and the pocket center defined by the docking contact residues. An initial 200 ps test simulation of each system was additionally performed prior to the production runs as a pre-equilibration check of system preparation, force-field assignment, and initial ligand pose; this test run was not used for any quantitative analysis, and all reported metrics were derived exclusively from the unrestrained production trajectories.

---

## 可选补充句（按需选用）

- **关于膜体系搭建**（如期刊要求详述）：
  > The SLC7A11 structure (PDB ID: 7P9U, chain B) was aligned along the membrane normal (z-axis) according to its predicted transmembrane orientation, and a POPC bilayer was assembled around the protein using the `gmx membrane` tool. The system was subsequently solvated, neutralized, and supplemented with 0.15 M NaCl.

- **关于收敛说明**（可在 Results 或 Methods 末尾）：
  > Equilibration of the production trajectories was verified by the plateau behavior of the backbone and ligand RMSD, the stable radius of gyration, and the persistent occupancy of the key protein–ligand hydrogen bonds; metrics were computed over the full production trajectory, and no restraints were applied during production runs.

---

## 使用注意

1. 力场电荷方法（RESP/BCC）请按实际配体参数化流程写（acpype 默认 BCC，若用 RESP 请改）；
2. 压力耦合组名称、盒子类型（dodecahedron/rhomboid）按实际搭建写；
3. "200 ps test simulation as pre-equilibration check" 一句对应补充说明第 8 条，与 `preequilibration_wording.md` 保持一致；
4. 若最终实际模拟时长有调整，请同步修改 "50 ns / 100 ns" 与 Slurm/mdp 中的 nsteps。
