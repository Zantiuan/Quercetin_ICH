# -*- coding: utf-8 -*-
"""
按时长分档生成"槲皮素 MD 运行包"。
目标：别人拿到 ZIP 后，按时长索引进入对应目录即可直接跑 MD。
本版修复了旧脚本中会导致 grompp/mdrun 失败的技术错误。
"""
import os
import shutil
import subprocess
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.join(ROOT, "Quercetin_MD_package")
ZIP = os.path.join(ROOT, "Quercetin_MD_package_by_duration.zip")

if os.path.isdir(PKG):
    shutil.rmtree(PKG)
os.makedirs(PKG)

# ---------------------------------------------------------------------------
# 体系定义：按时长分档
# ---------------------------------------------------------------------------
SYSTEMS = [
    dict(d="100ns_SLC7A11_membrane", sys="SLC7A11", pdb="7P9U", chain="B",
         dur="100 ns", nsteps=50000000, nstxout_prod=10000, nstxout_eq=10000,
         membrane=True, wall="240:00:00", job="SLC7A11_100ns", seed=1990711,
         note="跨膜转运蛋白，POPC 双分子层，semiisotropic 压力耦合"),
    dict(d="50ns_KEAP1", sys="KEAP1", pdb="7K2N", chain="A",
         dur="50 ns", nsteps=25000000, nstxout_prod=5000, nstxout_eq=10000,
         membrane=False, wall="120:00:00", job="KEAP1_50ns", seed=1990712,
         note="可溶性 Kelch 结构域，isotropic 压力耦合"),
    dict(d="50ns_TFR1_full", sys="TFR1", pdb="1CX8", chain="A+B",
         dur="50 ns", nsteps=25000000, nstxout_prod=5000, nstxout_eq=10000,
         membrane=False, wall="120:00:00", job="TFR1_50ns", seed=1990713,
         note="胞外域同源二聚体，投稿前最终版（推荐），isotropic"),
    dict(d="10ns_TFR1_pilot", sys="TFR1", pdb="1CX8", chain="A+B",
         dur="10 ns", nsteps=5000000, nstxout_prod=5000, nstxout_eq=10000,
         membrane=False, wall="48:00:00", job="TFR1_10ns", seed=1990713,
         note="胞外域同源二聚体，快速预模拟 pilot，isotropic"),
]


def mdp_common(s):
    return f"""; ---- 边界条件与截断（三体系统一）----
pbc           = xyz
cutoff-scheme = Verlet
nstlist       = 10
vdwtype       = cutoff
rlist         = 1.0
rvdw          = 1.0
rcoulomb      = 1.0
coulombtype   = PME
pme-tolerance = 1e-5
fourierspacing = 0.12
"""


def mdp_em(s):
    return f"""; ============================================================================
; {s['sys']} — [1/4] 能量最小化（EM，平衡阶段）
; integrator = steep：最速下降法（不是 sd 随机动力学）
; 位置约束由 topol.top 中的 #ifdef POSRES 激活（pdb2gmx 自带 posre.itp）
; ============================================================================
integrator = steep          ; 最速下降
emtol      = 100            ; 收敛容差 kJ mol-1 nm-1；难收敛可放宽到 1000
emstep     = 0.01
nsteps     = 50000          ; 膜体系可增至 100000
define     = -DPOSRES
{mdp_common(s)}; ---- 约束：氢键 LINCS ----
constraint-algorithm = lincs
constraints          = h-bonds
lincs-iter           = 1
lincs-order          = 4
tcoupl = no
pcoupl = no
gen-vel = no
nstlog     = 100
nstenergy  = 100
nstxout    = 1000
"""


def mdp_nvt(s):
    if s["membrane"]:
        press = "; NVT：无压力耦合\npcoupl = no"
    else:
        press = "; NVT：无压力耦合\npcoupl = no"
    return f"""; ============================================================================
; {s['sys']} — [2/4] NVT 平衡 200 ps（平衡阶段，约束蛋白重原子）
; nsteps = 100000 × dt 0.002 ps = 200 ps
; ============================================================================
integrator = md
dt         = 0.002
nsteps     = 100000
define     = -DPOSRES        ; 仅在 NVT/NPT 约束蛋白重原子
{press}
tcoupl  = v-rescale
tc-grps = System              ; 温度耦合组：单一 System（tau_t/ref_t 各 1 个值）
tau-t   = 0.1
ref-t   = 300
gen-vel    = yes              ; NVT 从无速度结构开始，需生成速度
gen-temp   = 300
gen-seed   = {s['seed']}
{mdp_common(s)}constraint-algorithm = lincs
constraints          = h-bonds
lincs-iter           = 1
lincs-order          = 4
nstlog     = 1000
nstenergy  = 1000
nstxout    = {s['nstxout_eq']}
"""


def mdp_npt(s):
    if s["membrane"]:
        pc = """; ---- 压力耦合：Parrinello-Rahman，半各向异性（膜体系标准）----
; 注意：tc-grps 只在上面温度耦合段定义一次，此处不得重复定义
; ref-p 两个值分别对应 xy（膜面内）与 z（膜法向）
pcoupl      = Parrinello-Rahman
pcoupltype  = semiisotropic
ref-p       = 1.0 1.0
tau-p       = 5.0 5.0"""
    else:
        pc = """; ---- 压力耦合：Parrinello-Rahman，各向同性 ----
; 注意：tc-grps 只在上面温度耦合段定义一次，此处不得重复定义
; isotropic 只需 1 个 ref-p / tau-p 值
pcoupl      = Parrinello-Rahman
pcoupltype  = isotropic
ref-p       = 1.0
tau-p       = 2.0"""
    return f"""; ============================================================================
; {s['sys']} — [3/4] NPT 平衡 200 ps（平衡阶段，约束蛋白重原子）
; ============================================================================
integrator = md
dt         = 0.002
nsteps     = 100000
define     = -DPOSRES
tcoupl  = v-rescale
tc-grps = System
tau-t   = 0.1
ref-t   = 300
{pc}
gen-vel = no                  ; 从 NVT.cpt 续算，勿重新生成速度
{mdp_common(s)}constraint-algorithm = lincs
constraints          = h-bonds
lincs-iter           = 1
lincs-order          = 4
nstlog     = 1000
nstenergy  = 1000
nstxout    = {s['nstxout_eq']}
"""


def mdp_prod(s):
    if s["membrane"]:
        pc = """; ---- 压力耦合：半各向异性（膜体系）----
pcoupl      = Parrinello-Rahman
pcoupltype  = semiisotropic
ref-p       = 1.0 1.0
tau-p       = 5.0 5.0"""
    else:
        pc = """; ---- 压力耦合：各向同性（可溶体系）----
pcoupl      = Parrinello-Rahman
pcoupltype  = isotropic
ref-p       = 1.0
tau-p       = 2.0"""
    return f"""; ============================================================================
; {s['sys']} — [4/4] 无约束生产模拟 {s['dur']}（生产模拟阶段）
; nsteps = {s['nsteps']:,} × dt 0.002 ps = {s['dur']}
; 论文所有定量指标仅基于本阶段轨迹（PROD.xtc）
; 前置：已完成 NPT 平衡；不设 POSRES（无位置约束）
; ============================================================================
integrator = md
dt         = 0.002
nsteps     = {s['nsteps']}       ; {s['dur']}
tcoupl  = v-rescale
tc-grps = System
tau-t   = 0.1
ref-t   = 300
{pc}
gen-vel = no                  ; 从 NPT.cpt 续算
{mdp_common(s)}constraint-algorithm = lincs
constraints          = h-bonds
lincs-iter           = 1
lincs-order          = 4
nstlog     = 1000
nstenergy  = 1000
nstxout    = {s['nstxout_prod']}
"""


def slurm(s):
    return f"""#!/bin/bash
#SBATCH --job-name={s['job']}
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time={s['wall']}
#SBATCH --output={s['job']}_%j.out
#SBATCH --error={s['job']}_%j.err
#
# ============================================================================
# 体系：Quercetin + {s['sys']}（PDB {s['pdb']}, chain {s['chain']}）
# 生产模拟时长：{s['dur']}　类型：{'POPC 膜体系' if s['membrane'] else '可溶性体系'}
# 流程：EM -> NVT 200 ps -> NPT 200 ps -> PROD {s['dur']}
# 用法：cd 到本目录后 sbatch run.slurm
# 断点续跑：每个阶段成功后写 .done 标记；重复提交会自动跳过已完成阶段
# ============================================================================
set -euo pipefail
module purge
module load gromacs/2021.5-cuda      # 按集群实际模块名修改
export OMP_NUM_THREADS=${{SLURM_CPUS_PER_TASK:-4}}

HERE="$(cd "$(dirname "$0")" && pwd)"
MDP="$HERE/mdp"
WORK="$HERE/run"
mkdir -p "$WORK"
cd "$WORK"

# ---- 从体系搭建结果拷贝输入（由同目录 prepare_*.sh 生成）----
SRC="${{SYSTEM_SRC:-$HERE/build}}"
for f in topol.top start.gro; do
    [ -f "$f" ] || cp -n "$SRC/$f" "./$f"
done
cp -n "$SRC"/*.itp ./ 2>/dev/null || true
[ -f topol.top ] || {{ echo "缺少 topol.top：请先运行 prepare_*.sh"; exit 1; }}
[ -f start.gro ] || {{ echo "缺少 start.gro：请先运行 prepare_*.sh"; exit 1; }}

run_stage() {{
    local name="$1" mdpf="$2" prev="$3"
    if [ -f "$name.done" ]; then echo "[$name] 已完成，跳过"; return 0; fi
    echo "=== [$name] grompp ==="
    case "$name" in
        EM)   gmx grompp -f "$MDP/$mdpf" -c start.gro -p topol.top -o EM.tpr   -maxwarn 2 ;;
        NVT)  gmx grompp -f "$MDP/$mdpf" -c EM.gro   -r EM.gro   -p topol.top -o NVT.tpr  -maxwarn 2 ;;
        NPT)  gmx grompp -f "$MDP/$mdpf" -c NVT.gro  -r NVT.gro -t NVT.cpt -p topol.top -o NPT.tpr -maxwarn 2 ;;
        PROD) gmx grompp -f "$MDP/$mdpf" -c NPT.gro -t NPT.cpt -e NPT.edr -p topol.top -o PROD.tpr -maxwarn 2 ;;
    esac
    echo "=== [$name] mdrun ==="
    if [ "$name" = "PROD" ] && [ -f PROD.cpt ]; then
        gmx mdrun -deffn PROD -cpi PROD.cpt -append -cpt 60 -v   # 检查点续跑
    else
        gmx mdrun -deffn "$name" -cpt 60 -v
    fi
    touch "$name.done"
}}

run_stage EM   EM.mdp
run_stage NVT  NVT.mdp
run_stage NPT  NPT.mdp
run_stage PROD PROD.mdp

echo "{s['sys']} {s['dur']} 生产模拟完成。"
echo "产物：run/PROD.xtc  run/PROD.edr  run/PROD.tpr"
"""


def prepare_soluble(s):
    return f"""#!/bin/bash
# ============================================================================
# {s['sys']} 体系准备（PDB {s['pdb']}, chain {s['chain']}，可溶性）
# 生成 build/topol.top 与 build/start.gro，供 run.slurm 使用
# 用法：bash prepare_system.sh <protein.pdb> [配体残基名，默认 UNL]
# 依赖：GROMACS 2021.5+、acpype（GAFF2 配体参数化）
# ============================================================================
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PDB_IN="${{1:?用法：bash prepare_system.sh protein.pdb [LIG_RESNAME]}}"
LIGRES="${{2:-UNL}}"
cd "$HERE"
mkdir -p build && cd build
cp "$PDB_IN" ./protein.pdb

echo "[1/5] pdb2gmx：加氢 + amber99sb-ildn + TIP3P ..."
gmx pdb2gmx -f protein.pdb -o protein_processed.gro -p topol.top -i posre.itp \\
    -ff amber99sb-ildn -water tip3p -ignh

echo "[2/5] 定义盒子并溶剂化 ..."
gmx editconf -f protein_processed.gro -o boxed.gro -c -d 1.0 -bt cubic
gmx solvate -cp boxed.gro -cs spc216.gro -o solv.gro -p topol.top

echo "[3/5] 加 0.15 M NaCl 并中和电荷 ..."
gmx grompp -f ../mdp/EM.mdp -c solv.gro -p topol.top -o ions.tpr -maxwarn 2
printf 'SOL\\n' | gmx genion -s ions.tpr -o start.gro -p topol.top \\
    -pname NA -nname CL -neutral -conc 0.15

echo "[4/5] 配体 quercetin 参数化（GAFF2，acpype）..."
echo "  请先单独运行：acpype -i quercetin.mol2 -b {s['sys']}_LIG -c gas"
echo "  生成 {s['sys']}_LIG_acpype/ 后，将 *GMX.itp 拷为 lig.itp："
echo "      cp {s['sys']}_LIG_acpype/{s['sys']}_LIG_GMX.itp ./lig.itp"
if [ -f lig.itp ]; then
    python - <<'PY'
p = "topol.top"
t = open(p, encoding="utf-8").read()
if '#include "lig.itp"' not in t:
    t = t.replace("[ system ]", '#include "lig.itp"\\n\\n[ system ]', 1)
    lines = t.splitlines()
    out = []
    for ln in lines:
        out.append(ln)
        if ln.strip().startswith("Protein"):
            out.append("LIG      1")
    t = "\\n".join(out) + "\\n"
    open(p, "w", encoding="utf-8").write(t)
    print("已将 lig.itp 与 LIG 1 写入 topol.top")
PY
else
    echo "警告：未找到 lig.itp，请先完成 acpype 参数化并拷贝，再手动更新 topol.top。"
fi

echo "[5/5] 确认位置约束条件包含 ..."
grep -q 'POSRES' topol.top || echo "警告：topol.top 缺少 #ifdef POSRES 段落，请手动加入：\\n#ifdef POSRES\\n#include \\"posre.itp\\"\\n#endif"

echo "体系准备完成：build/topol.top  build/start.gro"
echo "下一步：sbatch run.slurm"
"""


def prepare_membrane(s):
    return f"""#!/bin/bash
# ============================================================================
# SLC7A11 跨膜体系准备（PDB 7P9U chain B）
# POPC 双层 + TIP3P + 0.15 M NaCl；生成 build/topol.top 与 build/start.gro
# 用法：bash prepare_membrane.sh <oriented_protein.pdb> [配体残基名，默认 UNL]
# 依赖：GROMACS 2021.5+（gmx membrane）、PPM/OPM（跨膜取向）
# ----------------------------------------------------------------------------
# 若本机 GROMACS 无 gmx membrane 模块：请用 insane.py 或 CHARMM-GUI 生成
# POPC-蛋白体系，存为 membrane.gro + topol.top，然后从本脚本 [4/5] 继续。
# ============================================================================
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PDB_IN="${{1:?用法：bash prepare_membrane.sh oriented_protein.pdb [LIG_RESNAME]}}"
LIGRES="${{2:-UNL}}"
LIPID=POPC
cd "$HERE"
mkdir -p build && cd build
cp "$PDB_IN" ./protein.pdb

echo "[1/5] pdb2gmx ..."
gmx pdb2gmx -f protein.pdb -o protein_processed.gro -p topol.top -i posre.itp \\
    -ff amber99sb-ildn -water tip3p -ignh

echo "[2/5] 插入 POPC 双分子层 ..."
echo "  跨膜区必须沿 z 轴！请用 PPM/OPM 确认取向后再运行。"
gmx membrane -f protein_processed.gro -o membrane.gro \\
    -ff amber99sb-ildn -l $LIPID -density 1.1 -z 4.0 -d 0 -center

echo "[3/5] 溶剂化 ..."
gmx solvate -cp membrane.gro -cs spc216.gro -o solv.gro -p topol.top

echo "[4/5] 加 0.15 M NaCl（注意 genion 必须带 -f）..."
gmx grompp -f ../mdp/EM.mdp -c solv.gro -p topol.top -o ions.tpr -maxwarn 2
printf 'SOL\\n' | gmx genion -s ions.tpr -f solv.gro -o start.gro -p topol.top \\
    -pname NA -nname CL -neutral -conc 0.15

echo "[5/5] 配体 quercetin（GAFF2 / acpype）并入拓扑 ..."
echo "  acpype -i quercetin.mol2 -b SLC7A11_LIG -c gas"
echo "  cp SLC7A11_LIG_acpype/SLC7A11_LIG_GMX.itp ./lig.itp"
if [ -f lig.itp ]; then
    python - <<'PY'
p = "topol.top"
t = open(p, encoding="utf-8").read()
if '#include "lig.itp"' not in t:
    t = t.replace("[ system ]", '#include "lig.itp"\\n\\n[ system ]', 1)
    out = []
    for ln in t.splitlines():
        out.append(ln)
        if ln.strip().startswith("Protein"):
            out.append("LIG      1")
    open(p, "w", encoding="utf-8").write("\\n".join(out) + "\\n")
    print("已将 lig.itp 与 LIG 1 写入 topol.top")
PY
else
    echo "警告：未找到 lig.itp，请完成 acpype 后手动并入 topol.top。"
fi

echo "体系准备完成：build/topol.top  build/start.gro"
echo "下一步：sbatch run.slurm"
"""


def folder_readme(s):
    return f"""# {s['dur']} 档 — Quercetin + {s['sys']}

- **受体**：PDB {s['pdb']}, chain {s['chain']}
- **类型**：{s['note']}
- **生产模拟时长**：{s['dur']}（nsteps = {s['nsteps']:,}，dt = 2 fs）
- **论文用途**：{'主结果图（Fig 4）' if s['sys'] != 'TFR1' or '50ns' in s['d'] else 'pilot 预模拟，用于快速核查；投稿前建议改用 50ns_TFR1_full/'}

## 本目录内容（自包含）

| 文件 | 说明 |
|---|---|
| `mdp/EM.mdp` | 能量最小化（steepest descent，平衡阶段） |
| `mdp/NVT.mdp` | NVT 平衡 200 ps，约束蛋白重原子 |
| `mdp/NPT.mdp` | NPT 平衡 200 ps，约束蛋白重原子 |
| `mdp/PROD.mdp` | 无约束生产模拟 {s['dur']} |
| `prepare_*.sh` | 体系搭建：pdb2gmx → 溶剂/离子 →（膜）→ 配体并入 |
| `run.slurm` | GPU 作业：EM → NVT → NPT → PROD，支持断点续跑 |

## 运行（3 步）

```bash
cd {s['d']}

# 1. 体系准备（按提示准备配体的 quercetin.mol2）
bash {'prepare_membrane.sh' if s['membrane'] else 'prepare_system.sh'} <蛋白PDB或取向PDB>

# 2. 提交作业（按集群实际修改 module load / partition）
sbatch run.slurm

# 3. 跑完后做后处理（见上层 00_DURATION_GUIDE.md）
```

## 关键检查点

- 平衡阶段（EM/NVT/NPT）与生产模拟（PROD）严格分开；论文指标只用 `run/PROD.xtc`。
- 重复提交 `run.slurm` 会跳过已完成阶段（`.done` 标记）；PROD 中断后自动从 `PROD.cpt` 续跑。
- 若 `grompp` 报 `POSRES` 相关错误：确认 `topol.top` 含 `#ifdef POSRES / #include "posre.itp" / #endif`。
- 若 `gmx membrane` 不可用：用 insane.py / CHARMM-GUI 生成膜体系后从 `[4/5]` 继续。
"""


# ---------------------------------------------------------------------------
# 生成各时长档目录
# ---------------------------------------------------------------------------
for s in SYSTEMS:
    d = os.path.join(PKG, s["d"])
    os.makedirs(os.path.join(d, "mdp"))
    for name, content in [
        ("EM.mdp", mdp_em(s)), ("NVT.mdp", mdp_nvt(s)),
        ("NPT.mdp", mdp_npt(s)), ("PROD.mdp", mdp_prod(s)),
        ("run.slurm", slurm(s)),
        ("README.md", folder_readme(s)),
    ]:
        with open(os.path.join(d, "mdp" if name.endswith(".mdp") else "",
                               name if not name.endswith(".mdp") else name),
                  "w", encoding="utf-8") as f:
            f.write(content)
    prep_name = "prepare_membrane.sh" if s["membrane"] else "prepare_system.sh"
    with open(os.path.join(d, prep_name), "w", encoding="utf-8") as f:
        f.write(prepare_membrane(s) if s["membrane"] else prepare_soluble(s))

# ---------------------------------------------------------------------------
# 公共脚本
# ---------------------------------------------------------------------------
common = os.path.join(PKG, "00_common")
os.makedirs(common)

POST = r"""#!/bin/bash
# ============================================================================
# MD 生产轨迹后处理（支持 KEAP1 / SLC7A11 / TFR1）
# 用法：bash postprocess_md.sh <体系名> [工作目录]
#   体系名：KEAP1 | SLC7A11 | TFR1
#   工作目录：含 PROD.xtc / PROD.tpr 的目录，默认当前目录
# 所有分析均基于生产模拟轨迹（PROD.xtc），不使用平衡阶段轨迹。
# ============================================================================
set -euo pipefail
SYS="${1:?用法：bash postprocess_md.sh KEAP1|SLC7A11|TFR1 [工作目录]}"
WORK="${2:-.}"
cd "$WORK"
TRAJ="${TRAJ:-PROD.xtc}"
TPR="${TPR:-PROD.tpr}"
NDX="${NDX:-index_${SYS}.ndx}"
BB="${BB:-Backbone}"; LIGG="${LIGG:-LIG}"; POCKET="${POCKET:-Pocket}"
for f in "$TRAJ" "$TPR"; do [ -f "$f" ] || { echo "缺少 $f"; exit 1; }; done

# ---- 构建索引（若不存在）。LIGRES 按实际配体残基名设置，默认 UNL ----
if [ ! -f "$NDX" ]; then
    LIGRES="${LIGRES:-UNL}"
    echo "构建索引 $NDX（配体残基名：$LIGRES）..."
    gmx select -s "$TPR" \
        -select "name $BB backbone" \
                "name $LIGG resname $LIGRES" \
                "name $POCKET resname $LIGRES around 5" \
        -on "$NDX"
fi

echo "=== [1/6] RMSD：蛋白主链 ==="
gmx rms -f "$TRAJ" -s "$TPR" -n "$NDX" -fit rot+trans \
    -o "rmsd_backbone_${SYS}.xvg" <<EOF
$BB
$BB
EOF

echo "=== [2/6] RMSD：配体 ==="
gmx rms -f "$TRAJ" -s "$TPR" -n "$NDX" -fit rot+trans \
    -o "rmsd_ligand_${SYS}.xvg" <<EOF
$BB
$LIGG
EOF

echo "=== [3/6] RMSF：按残基 ==="
gmx rmsf -f "$TRAJ" -s "$TPR" -n "$NDX" -res \
    -o "rmsf_${SYS}.xvg" <<EOF
$BB
EOF

echo "=== [4/6] 回转半径 Rg ==="
gmx gyrate -f "$TRAJ" -s "$TPR" -n "$NDX" \
    -o "rg_${SYS}.xvg" <<EOF
$BB
EOF

echo "=== [5/6] 氢键占有率（两步法，GROMACS 通用写法）==="
gmx hbond -f "$TRAJ" -s "$TPR" -n "$NDX" -a \
    -num "hbond_num_${SYS}.xvg" -hbn "hbond_${SYS}.ndx" <<EOF
Protein
$LIGG
EOF
gmx hbond -f "$TRAJ" -s "$TPR" -n "$NDX" \
    -hbn "hbond_${SYS}.ndx" -occ "hbond_occ_${SYS}.xvg"

echo "=== [6/6] 配体-口袋中心距离 ==="
gmx distance -f "$TRAJ" -s "$TPR" -n "$NDX" \
    -select "com of group \"$POCKET\" plus com of group \"$LIGG\"" \
    -oall "lig_pocket_dist_${SYS}.xvg"

echo "后处理完成："
ls -1 ${SYS}*.xvg
"""
with open(os.path.join(common, "postprocess_md.sh"), "w", encoding="utf-8") as f:
    f.write(POST)

ENV = r"""#!/bin/bash
# 运行环境自检：在集群登录节点运行 bash env_check.sh
set -u
echo "== GROMACS =="; command -v gmx && gmx --version | head -5 || echo "未找到 gmx"
echo "== Slurm =="; command -v sbatch || echo "未找到 sbatch"
echo "== GPU =="; command -v nvidia-smi && nvidia-smi --query-gpu=name --format=csv,noheader || echo "未检测到 GPU"
echo "== Python =="; command -v python3 && python3 -c "import matplotlib,numpy; print('matplotlib',matplotlib.__version__,'numpy',numpy.__version__)" || echo "缺 matplotlib/numpy"
echo "== acpype =="; command -v acpype || echo "未找到 acpype（配体参数化用）"
"""
with open(os.path.join(common, "env_check.sh"), "w", encoding="utf-8") as f:
    f.write(ENV)

# 复制绘图脚本与 4 份论文文字材料
src_plot = os.path.join(ROOT, "md_workflow", "plot_md_figures.py")
shutil.copy(src_plot, os.path.join(common, "plot_md_figures.py"))
docs = os.path.join(PKG, "00_docs")
os.makedirs(docs)
for fn in ["methods_MD_IJMS.md", "convergence_criteria.md",
           "figure_caption_MD.md", "preequilibration_wording.md"]:
    shutil.copy(os.path.join(ROOT, "md_workflow", "docs", fn), os.path.join(docs, fn))

# ---------------------------------------------------------------------------
# 顶层说明
# ---------------------------------------------------------------------------
TOP = r"""# 槲皮素–SLC7A11 / KEAP1 / TFR1 分子动力学运行包（按时长分档）

本包把论文中"需要跑 MD"的全部内容按**生产模拟时长**分成 4 档，每档自包含
（mdp + 体系准备 + GPU 提交脚本 + 说明）。发给集群同事后，按 `00_DURATION_GUIDE.md`
的时长索引进入对应目录，即可直接运行。

## 时长索引（先看这里）

| 生产时长 | 目录 | 体系 | 类型 | 论文用途 |
|---|---|---|---|---|
| **100 ns** | `100ns_SLC7A11_membrane/` | SLC7A11（7P9U, chain B） | POPC 膜体系 | 主结果（Fig 4） |
| **50 ns** | `50ns_KEAP1/` | KEAP1（7K2N, chain A） | 可溶性 | 主结果（Fig 4） |
| **50 ns** | `50ns_TFR1_full/` | TFR1（1CX8, chains A+B） | 可溶性二聚体 | **投稿前推荐版** |
| **10 ns** | `10ns_TFR1_pilot/` | TFR1（1CX8, chains A+B） | 可溶性二聚体 | 快速预模拟 pilot |

> TFR1 两档二选一：时间紧先用 10 ns pilot 看稳定性；正式投稿建议用 50 ns full，
> 与 KEAP1 时长一致，避免审稿人质疑"为何 TFR1 特别短"。

## 统一参数

蛋白 AMBER99SB-ILDN；配体 quercetin 用 GAFF2（acpype）；水 TIP3P；0.15 M NaCl；
300 K（v-rescale）；Parrinello-Rahman 压浴（可溶体系 isotropic、膜体系 semiisotropic）；
LINCS 约束氢键；2 fs 步长；PME 静电，1.0 nm 截断。

**流程严格分段**：EM（steepest descent）→ NVT 200 ps（约束蛋白重原子）→
NPT 200 ps（约束蛋白重原子）→ 无约束生产模拟。论文指标**只**基于生产轨迹。

## 目录结构

```
Quercetin_MD_package/
├── README.md                    本说明
├── 00_DURATION_GUIDE.md         按时长的完整操作指引 + 后处理 + 绘图
├── 00_common/
│   ├── env_check.sh             环境自检
│   ├── postprocess_md.sh        轨迹后处理（RMSD/RMSF/Rg/氢键/距离）
│   └── plot_md_figures.py       xvg 绘图（SCI 风格，自动识别体系）
├── 00_docs/                     论文 Methods / 图注 / 收敛标准 / 措辞
├── 100ns_SLC7A11_membrane/      ┐
├── 50ns_KEAP1/                  ├ 每档自包含：mdp/ + prepare_*.sh + run.slurm + README.md
├── 50ns_TFR1_full/              │
└── 10ns_TFR1_pilot/             ┘
```

## 三步运行（以 50ns_KEAP1 为例）

```bash
cd 50ns_KEAP1
bash ../00_common/env_check.sh        # 可选：环境自检
bash prepare_system.sh protein.pdb    # 体系准备 → build/topol.top, build/start.gro
sbatch run.slurm                      # EM → NVT → NPT → 50 ns PROD
```

跑完后按 `00_DURATION_GUIDE.md` 用 `00_common/postprocess_md.sh` 做后处理、
用 `00_common/plot_md_figures.py` 出图。

## 相对旧版的修正（重要）

本包修正了旧脚本中会导致运行失败的问题，请勿再用旧版 `md_workflow/slurm/`：

1. `mdrun -deffn` 后接输出前缀而非 mdp 文件；EM 阶段补上 `grompp` 生成 tpr。
2. EM 改用 `integrator = steep`（旧版误写 `sd` 随机动力学）。
3. NPT/PROD 删除重复的 `tc-grps`（旧版温度段与压力段各定义一次，grompp 报错）。
4. `isotropic` 的 `ref-p`/`tau-p` 改为单值（旧版写成两个值）；NPT 改 `gen-vel = no`。
5. 膜体系 `genion` 补上 `-f`（旧版缺失）；后处理氢键改两步法、距离选择用 `plus`。

## 说明

本包只含脚本、参数与文字，**不含任何模拟结果**；实际数值以集群运行输出为准。
"""
with open(os.path.join(PKG, "README.md"), "w", encoding="utf-8") as f:
    f.write(TOP)

GUIDE = r"""# 按时长的操作指引（00_DURATION_GUIDE.md）

## 1. 该跑哪一档？

| 你的目的 | 推荐 |
|---|---|
| 完整复现论文主结果 | 100ns_SLC7A11_membrane + 50ns_KEAP1 + 50ns_TFR1_full |
| 先快速验证对接姿态稳不稳 | 10ns_TFR1_pilot（约 1–2 天） |
| 算力/机时有限 | 三体系都先跑 10 ns（把对应目录 PROD.mdp 的 nsteps 改为 5000000），确认稳定再延长 |
| 投稿前定稿 | TFR1 用 50 ns full，与 KEAP1 对齐 |

## 2. 运行前核对

```bash
bash 00_common/env_check.sh
```
需：GROMACS 2021.5+（CUDA 版）、Slurm、GPU；配体参数化需 acpype；出图需 python3 + matplotlib + numpy。
按集群实际修改 `run.slurm` 的 `module load gromacs/...` 与 `#SBATCH --partition`。

## 3. 每档运行

```bash
cd <时长目录>
bash prepare_*.sh <结构文件>        # 生成 build/topol.top、build/start.gro
# 配体：先 acpype -i quercetin.mol2 -b <NAME>_LIG -c gas
#      再 cp <NAME>_LIG_acpype/<NAME>_LIG_GMX.itp build/lig.itp 并重跑准备脚本
sbatch run.slurm
```
可重复提交：已完成阶段自动跳过；PROD 中断后从 `PROD.cpt` 续跑。

## 4. 后处理（跑完后）

```bash
cd <时长目录>/run
bash ../../00_common/postprocess_md.sh KEAP1 .     # 体系名按实际：KEAP1/SLC7A11/TFR1
```
输出（xvg）：`rmsd_backbone_*`、`rmsd_ligand_*`、`rmsf_*`、`rg_*`、
`hbond_occ_*`、`lig_pocket_dist_*`。
若配体残基名不是默认 `UNL`：`LIGRES=<实际残基名> bash ../../00_common/postprocess_md.sh ...`。

## 5. 绘图

```bash
python3 ../../00_common/plot_md_figures.py .
```
输出收敛图（RMSD/Rg/距离）与动态图（RMSF/氢键占有率/距离分布），按体系自动配色。

## 6. 收敛判定（摘要，详见 00_docs/convergence_criteria.md）

- **稳定**：主链 RMSD 进入平台期无单调漂移；Rg 平稳；配体-口袋距离单峰且维持低值；关键氢键占有率 ≥50%。
- **需延长**：RMSD 持续上升、配体距离开始增大、氢键占有率持续走低。
- **配体跑出口袋**：先核实索引组与起始姿态 → 归因（力场/质子化/口袋定义）→ 分层如实报告，不删时段、可延长模拟。

## 7. 常见问题

| 现象 | 处理 |
|---|---|
| `tc-grps` / `ref_t` 数量不符 | 确认未重复定义 tc-grps；温度段仅一个 System |
| `POSRES` 报错 | topol.top 需含 `#ifdef POSRES` / `#include "posre.itp"` / `#endif` |
| 无 `gmx membrane` | 用 insane.py / CHARMM-GUI 建膜，从准备脚本 `[4/5]` 继续 |
| grompp 警告过多 | 先将 `-maxwarn 2` 改回 0，逐条处理真实警告 |
"""
with open(os.path.join(PKG, "00_DURATION_GUIDE.md"), "w", encoding="utf-8") as f:
    f.write(GUIDE)

# ---------------------------------------------------------------------------
# 校验
# ---------------------------------------------------------------------------
problems = []
for s in SYSTEMS:
    d = os.path.join(PKG, s["d"])
    for fn in ["EM.mdp", "NVT.mdp", "NPT.mdp", "PROD.mdp"]:
        txt = open(os.path.join(d, "mdp", fn), encoding="utf-8").read()
        keys = [ln.split("=")[0].strip() for ln in txt.splitlines()
                if "=" in ln and not ln.strip().startswith(";")]
        if keys.count("tc-grps") != 1 and fn in ("NPT.mdp", "PROD.mdp", "NVT.mdp"):
            problems.append(f"{s['d']}/{fn}: tc-grps 定义 {keys.count('tc-grps')} 次")
    for fn in ["run.slurm",
               "prepare_membrane.sh" if s["membrane"] else "prepare_system.sh"]:
        p = os.path.join(d, fn)
        r = subprocess.run(["bash", "-n", p], capture_output=True, text=True)
        if r.returncode != 0:
            problems.append(f"{fn} 语法错误: {r.stderr.strip()}")

for fn in ["postprocess_md.sh", "env_check.sh"]:
    r = subprocess.run(["bash", "-n", os.path.join(common, fn)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        problems.append(f"{fn} 语法错误: {r.stderr.strip()}")

r = subprocess.run(["python", "-m", "py_compile",
                    os.path.join(common, "plot_md_figures.py")],
                   capture_output=True, text=True)
if r.returncode != 0:
    problems.append(f"plot_md_figures.py 语法错误: {r.stderr.strip()}")

pyc = os.path.join(common, "__pycache__")
if os.path.isdir(pyc):
    shutil.rmtree(pyc)

if problems:
    print("校验未通过：")
    for p in problems:
        print("  -", p)
    raise SystemExit(1)

# ---------------------------------------------------------------------------
# 打包
# ---------------------------------------------------------------------------
if os.path.exists(ZIP):
    os.remove(ZIP)
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk(PKG):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for f in files:
            if f.endswith((".pyc", ".pyo")):
                continue
            full = os.path.join(root, f)
            z.write(full, os.path.relpath(full, os.path.dirname(PKG)))

with zipfile.ZipFile(ZIP) as z:
    names = z.namelist()
    bad = z.testzip()

print(f"生成：{ZIP}")
print(f"文件数：{len(names)}，大小：{os.path.getsize(ZIP)/1024:.1f} KB")
print(f"ZIP 完整性：{'OK' if bad is None else 'BAD: ' + bad}")
print("目录清单（顶层）：")
for n in sorted(set(x.split('/')[1] if '/' in x else x for x in names)):
    print("  ", n)
