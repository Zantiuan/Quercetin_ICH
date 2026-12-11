# -*- coding: utf-8 -*-
"""
Build a self-contained molecular-docking deliverable package for the HPC team.

Contents
--------
00_SUMMARY/      docking results table (CSV + Markdown) and parameter sheet
01_CONFIG/       docking_config.json (box centers/sizes, exhaustiveness, seed)
02_RECEPTORS/    7 receptor PDB (protein coordinates used for docking)
03_LIGAND/       quercetin pdbqt/mol2/sdf + GAFF2 topology (itp/gro/top)
04_DOCKED_POSES/ 7 Vina outputs (9 modes) + vina logs + contact residues
05_COMPLEX_FOR_MD/  protein + best-docked-pose complex PDB for the 3 MD anchors
06_FIGURES/      Fig3 docking figures
07_SCRIPTS/      the script used to assemble complexes (this package's logic)

The complex PDB keeps the receptor chain ids and appends quercetin as a
separate chain (chain Z, residue name LIG, resid 901) so pdb2gmx / acpype can
be applied without clashing with protein chains.
"""
from __future__ import annotations

import csv
import json
import re
import shutil
from pathlib import Path

ROOT = Path(r"E:/WorkBuddy/2026-11-28-23-34-51")
DOCK = ROOT / "docking"
PKG = ROOT / "Quercetin_Docking_package"
ZIP = ROOT / "Quercetin_Docking_package.zip"

TARGETS = ["SLC7A11", "KEAP1", "TFR1", "HMOX1", "GSTM1", "NQO1", "GPX4"]
ANCHORS = {"SLC7A11", "KEAP1", "TFR1"}
MD_PLAN = {
    "SLC7A11": "100 ns, POPC membrane, semiisotropic",
    "KEAP1": "50 ns, soluble, isotropic",
    "TFR1": "10 ns pilot (extendable to 50 ns), soluble homodimer, isotropic",
    "HMOX1": "not selected for MD",
    "GSTM1": "not selected for MD",
    "NQO1": "not selected for MD",
    "GPX4": "not selected for MD (indirect Nrf2-mediated regulation)",
}
PDB_ID = {"SLC7A11": "7P9U", "KEAP1": "7K2N", "TFR1": "1CX8",
          "HMOX1": "6EHA", "GSTM1": "1XW6", "NQO1": "1KBO",
          "GPX4": "6HN3/6HKQ"}

# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def best_affinity_from_log(path: Path):
    """Return (affinity, rmsd_lb, rmsd_ub) of mode 1 from a Vina log."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"^\s*1\s+(-?\d+\.\d+)\s+([\d.]+)\s+([\d.]+)", text, re.M)
    if not m:
        return None
    return float(m.group(1)), float(m.group(2)), float(m.group(3))


def ligand_model1_from_pdbqt(path: Path):
    """Return ligand atom lines of MODEL 1 converted to PDB HETATM records."""
    atoms = []
    in_model = False
    with path.open(encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            if line.startswith("MODEL"):
                in_model = True
                continue
            if in_model and line.startswith("ENDMDL"):
                break
            if not in_model or not line.startswith(("ATOM", "HETATM")):
                continue
            name = line[12:16].strip()
            x, y, z = float(line[30:38]), float(line[38:46]), float(line[46:54])
            el = line[76:78].strip().upper() if len(line) > 76 else ""
            if not el:
                el = name[0] if not name[0].isdigit() else name[1]
            atoms.append((name, el, x, y, z))
    return atoms


def make_complex_pdb(target: str, receptor_pdb: Path, ligand_pdbqt: Path, out: Path):
    """Write receptor + best docked pose (MODEL 1) as one PDB coordinate file."""
    protein = []
    with receptor_pdb.open(encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            if line.startswith(("ATOM", "HETATM")):
                protein.append(line.rstrip("\n"))
    lig = ligand_model1_from_pdbqt(ligand_pdbqt)
    chain = "Z"
    resname = "LIG"
    resid = 901
    lig_lines = []
    for i, (name, el, x, y, z) in enumerate(lig, 1):
        atom_f = f"{name:<4s}"
        alt = " "
        res_f = f"{resname:>3s}"
        chain_f = chain
        resseq = f"{resid:4d}"
        line = (f"HETATM{len(protein)+i:5d} {atom_f}{alt}{res_f} {chain_f}{resseq}    "
                f"{x:8.3f}{y:8.3f}{z:8.3f}  1.00  0.00          {el:>2s}")
        lig_lines.append(line)
    body = protein + ["TER"] + lig_lines + ["TER", "END"]
    out.write_text("\n".join(body) + "\n", encoding="utf-8")
    return len(protein), len(lig)


def reset_dir(p: Path):
    if p.exists():
        shutil.rmtree(p)
    p.mkdir(parents=True)


# ---------------------------------------------------------------------------
# build
# ---------------------------------------------------------------------------

def main():
    if PKG.exists():
        shutil.rmtree(PKG)
    dirs = ["00_SUMMARY", "01_CONFIG", "02_RECEPTORS", "03_LIGAND",
            "04_DOCKED_POSES", "05_COMPLEX_FOR_MD", "06_FIGURES", "07_SCRIPTS"]
    for d in dirs:
        (PKG / d).mkdir(parents=True)

    cfg = json.loads((DOCK / "docking_config.json").read_text(encoding="utf-8"))

    # ---- 01 config -------------------------------------------------------
    shutil.copy2(DOCK / "docking_config.json", PKG / "01_CONFIG" / "docking_config.json")
    shutil.copy2(DOCK / "docking_config_original.json",
                 PKG / "01_CONFIG" / "docking_config_original.json")

    # ---- 02 receptors ----------------------------------------------------
    for t in TARGETS:
        src = DOCK / "prepared" / f"{t}_receptor.pdb"
        if src.exists():
            shutil.copy2(src, PKG / "02_RECEPTORS" / f"{t}_receptor.pdb")

    # ---- 03 ligand -------------------------------------------------------
    for name in ["quercetin.pdbqt", "quercetin.mol2", "quercetin.sdf"]:
        src = DOCK / "prepared" / name
        if src.exists():
            shutil.copy2(src, PKG / "03_LIGAND" / name)
    for name in ["quercetin.itp", "quercetin.gro", "quercetin.top"]:
        src = DOCK / "prepared" / "ligand_top" / name
        if src.exists():
            shutil.copy2(src, PKG / "03_LIGAND" / name)

    # ---- 04 docked poses -------------------------------------------------
    results = []
    for t in TARGETS:
        pdbqt = DOCK / "formal_docking" / f"{t}_quercetin_out.pdbqt"
        log = DOCK / "formal_docking" / f"{t}_vina.log"
        if pdbqt.exists():
            shutil.copy2(pdbqt, PKG / "04_DOCKED_POSES" / pdbqt.name)
        if log.exists():
            shutil.copy2(log, PKG / "04_DOCKED_POSES" / log.name)
        aff = best_affinity_from_log(log) if log.exists() else None
        results.append({
            "target": t,
            "pdb": PDB_ID[t],
            "affinity": aff[0] if aff else None,
            "rmsd_lb": aff[1] if aff else None,
            "rmsd_ub": aff[2] if aff else None,
            "anchor": "YES" if t in ANCHORS else "no",
            "md_plan": MD_PLAN[t],
        })
    contacts = DOCK / "formal_docking" / "TFR1_contacts.txt"
    if contacts.exists():
        shutil.copy2(contacts, PKG / "04_DOCKED_POSES" / "TFR1_contacts.txt")

    # ---- 05 complex for MD -----------------------------------------------
    complex_info = []
    for t in sorted(ANCHORS):
        rec = DOCK / "prepared" / f"{t}_receptor.pdb"
        lig = DOCK / "formal_docking" / f"{t}_quercetin_out.pdbqt"
        out = PKG / "05_COMPLEX_FOR_MD" / f"{t}_quercetin_complex.pdb"
        np_, nl = make_complex_pdb(t, rec, lig, out)
        complex_info.append((t, np_, nl))

    # ---- 06 figures ------------------------------------------------------
    for name in ["Fig3_docking.png", "Fig3a_docking_affinity.png",
                 "Fig3b_docking_poses.png"]:
        src = ROOT / "论文图表" / name
        if src.exists():
            shutil.copy2(src, PKG / "06_FIGURES" / name)

    # ---- 00 summary ------------------------------------------------------
    with (PKG / "00_SUMMARY" / "docking_results.csv").open("w", newline="",
                                                            encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["Target", "PDB", "Best affinity (kcal/mol)",
                    "RMSD l.b. (A)", "RMSD u.b. (A)", "MD anchor",
                    "Planned MD"])
        for r in results:
            w.writerow([r["target"], r["pdb"], r["affinity"],
                        r["rmsd_lb"], r["rmsd_ub"], r["anchor"], r["md_plan"]])

    lines = [
        "# Molecular docking results - quercetin vs. ferroptosis targets",
        "",
        "AutoDock Vina 1.2.5; scoring function = vina; exhaustiveness = 32;",
        "num_modes = 9; energy_range = 3 kcal/mol; random_seed = 42;",
        "grid spacing = 0.375 A; box = 22 x 22 x 22 A for every target.",
        "",
        "| Target | PDB | Best affinity (kcal/mol) | RMSD l.b./u.b. (A) | MD anchor | Planned MD |",
        "|---|---|---:|---|---|---|",
    ]
    for r in results:
        aff = f"{r['affinity']:.3f}" if r["affinity"] is not None else "n/a"
        rm = f"{r['rmsd_lb']:.2f}/{r['rmsd_ub']:.2f}" if r["rmsd_lb"] is not None else "-"
        lines.append(f"| {r['target']} | {r['pdb']} | {aff} | {rm} | "
                     f"{r['anchor']} | {r['md_plan']} |")
    lines += [
        "",
        "## Notes",
        "",
        "- The three anchor targets selected for MD are **SLC7A11, KEAP1 and TFR1**.",
        "- GPX4: the formal docking on the 6HN3 apo structure gave -4.651 kcal/mol;",
        "  the manuscript quotes -5.94 kcal/mol from an independent redocking against",
        "  the 6HKQ holo structure (pose approaching CYS46 at 1.9 A). GPX4 was not",
        "  selected for MD because quercetin is proposed to regulate GPX4 indirectly",
        "  through the KEAP1-Nrf2 axis.",
        "- TFR1 (1CX8) is a homodimer; the docking box was centred at the dimer",
        "  interface (transferrin-binding site). Contact residues span both chains;",
        "  see 04_DOCKED_POSES/TFR1_contacts.txt.",
        "- Affinities are Vina scores from a single docking run per target (seed 42);",
        "  they are hypotheses for structure-based interpretation, not binding free",
        "  energies. MM/PBSA or experimental validation is required for ranking.",
        "",
        "## Complex coordinate files for MD",
        "",
    ]
    for t, np_, nl in complex_info:
        lines.append(f"- `{t}_quercetin_complex.pdb`: {np_} receptor + {nl} ligand "
                     f"(LIG, chain Z, resid 901) atoms.")
    (PKG / "00_SUMMARY" / "docking_results.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")

    # ---- 07 scripts ------------------------------------------------------
    shutil.copy2(Path(__file__).resolve(), PKG / "07_SCRIPTS" / "build_docking_package.py")

    # ---- README ----------------------------------------------------------
    readme = """# 槲皮素分子对接结果交付包（对接 → MD 衔接）

本包汇总了槲皮素与 7 个铁死亡相关靶点的分子对接结果，重点提供三个 MD 锚定靶点
（SLC7A11 / KEAP1 / TFR1）可直接用于分子动力学模拟起点的蛋白-配体复合物坐标。
面向 HPC 工作组，文件按用途分目录组织，避免环境路径依赖。

## 一、对接方法（简述）

- 软件：AutoDock Vina 1.2.5
- 受体准备：PDB2PQR 加氢/去水 / 保留辅因子，Meeko 转 PDBQT；焦点残基按各靶点处理
- 配体：槲皮素（quercetin），Meeko 生成 PDBQT
- 搜索参数（每靶点一致）：box 22 × 22 × 22 Å，grid spacing 0.375 Å，
  exhaustiveness 32，num_modes 9，energy_range 3 kcal/mol，random seed 42
- 各靶点 box 中心、PDB 编号与处理备注见 `01_CONFIG/docking_config.json`

## 二、对接结果摘要

| 靶点 | PDB | 最佳亲和力 (kcal/mol) | MD 角色 | 计划 MD |
|---|---|---:|---|---|
| SLC7A11 | 7P9U (chain B) | -8.343 | anchor | 100 ns，POPC 膜，semiisotropic |
| KEAP1 | 7K2N (chain A) | -7.628 | anchor | 50 ns，可溶，isotropic |
| TFR1 | 1CX8 (chains A+B) | -7.594 | anchor | 10 ns pilot（可延至 50 ns），可溶同源二聚体 |
| HMOX1 | 6EHA | -8.772 | 非 anchor | 不做 MD |
| GSTM1 | 1XW6 | -7.161 | 非 anchor | 不做 MD |
| NQO1 | 1KBO | -6.997 | 非 anchor | 不做 MD |
| GPX4 | 6HN3/6HKQ | -4.651 / -5.94* | 非 anchor | 不做 MD（经 Nrf2 间接调控） |

\\* GPX4：6HN3 apo 正式对接为 -4.651；正文引用的是 6HKQ holo 重对接的 -5.94
（接近 CYS46 1.9 Å）。完整说明见 `00_SUMMARY/docking_results.md`。

**注意**：这些是 Vina 打分（单位 kcal/mol），仅用于结构解释与假说生成，
不等同于结合自由能。靶点排序需 MM/PBSA 或实验验证支撑。

## 三、目录结构

```
Quercetin_Docking_package/
├── 00_SUMMARY/          结果汇总（CSV + Markdown）
├── 01_CONFIG/           对接参数（box 中心/大小/exhaustiveness/seed）
├── 02_RECEPTORS/        7 个受体 PDB（对接所用蛋白坐标）
├── 03_LIGAND/           槲皮素 pdbqt/mol2/sdf + GAFF2 拓扑 itp/gro/top
├── 04_DOCKED_POSES/     7 个靶点的 Vina 输出（含 9 个 pose）+ 日志 + TFR1 接触残基
├── 05_COMPLEX_FOR_MD/   ★ 三个 anchor 的蛋白+对接配体复合物 PDB（MD 起点）
├── 06_FIGURES/          Fig3 对接图（三靶点版）
└── 07_SCRIPTS/          生成复合物的脚本（可复现）
```

## 四、给 HPC 工作组的使用说明

### 1. MD 起点复合物（推荐直接使用）
`05_COMPLEX_FOR_MD/` 下三个 PDB 已把各靶点受体与**最佳对接姿态（MODEL 1）**
合并：配体以残基名 `LIG`、链 `Z`、残基号 901 追加，不与蛋白链冲突。
- 可溶性体系（KEAP1、TFR1）：直接 `gmx pdb2gmx` 处理蛋白链，配体单独参数化。
- 膜体系（SLC7A11）：该 PDB 仅作配体坐标参考；正式建膜请用
  `Quercetin_MD_package_by_duration.zip` 中 `100ns_SLC7A11_membrane/` 的流程
  （需先按 PPM/OPM 确定跨膜取向）。

### 2. 配体拓扑
`03_LIGAND/quercetin.itp` 为 GAFF 拓扑示例；正式 MD 建议用 acpype 以
`quercetin.mol2` 重新生成 GAFF2 参数：
```
acpype -i quercetin.mol2 -b LIG -c gas
# 将 LIG_acpype/LIG_GMX.itp 作为 lig.itp 引入 topol.top
```

### 3. 复现复合物拼装
`07_SCRIPTS/build_docking_package.py` 含 `make_complex_pdb()` 逻辑：
从 `04_DOCKED_POSES/*_out.pdbqt` 提取 MODEL 1 配体坐标，追加到
`02_RECEPTORS/*_receptor.pdb`，即可重建 `05_COMPLEX_FOR_MD/` 中的文件。

### 4. 对接结果与 MD 的衔接
- 对接姿态是 MD 的**初始构象**；MD 的作用是验证该姿态在含水/膜环境中是否稳定。
- 收敛后需报告：主链 RMSD 平台期、Rg、氢键占有率、配体-口袋中心距离。
- TFR1 结合于同源二聚体界面；接触残基跨 A/B 链（TYR683/ARG680/ASP676 链 A；
  SER472/HIS684 链 B），详见 `04_DOCKED_POSES/TFR1_contacts.txt`。

## 五、配套 MD 运行包

完整的分时长 MD 运行包见同目录 `Quercetin_MD_package_by_duration.zip`，
含 100 ns SLC7A11（膜）/ 50 ns KEAP1 / 50 ns TFR1 full / 10 ns TFR1 pilot
四档，每档自带 mdp、Slurm 脚本与体系准备脚本。

本包仅包含对接结果与衔接说明；对接本身无需再跑，直接用本包坐标进入 MD 即可。
"""
    (PKG / "README.md").write_text(readme, encoding="utf-8")

    print("Package built at", PKG)
    print("Complex files:")
    for t, np_, nl in complex_info:
        print(f"  {t}: {np_} protein + {nl} ligand atoms")
    print("Summary:")
    for r in results:
        print(f"  {r['target']:10s} {r['affinity']}")


if __name__ == "__main__":
    main()
