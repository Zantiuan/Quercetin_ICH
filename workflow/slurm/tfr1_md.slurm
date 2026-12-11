#!/bin/bash
#SBATCH --job-name=TFR1_MD
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=48:00:00
#SBATCH --output=TFR1_MD_%j.out
#SBATCH --error=TFR1_MD_%j.err
#
# ============================================================================
# 体系③ Quercetin + TFR1（PDB 1CX8，胞外域同源二聚体，chains A + B）MD 全流程
# 阶段：EM -> NVT(200 ps) -> NPT(200 ps) -> 预模拟生产(10 ns pilot)
# 说明：TFR1 为可溶性胞外域二聚体，采用各向同性压力耦合（同 KEAP1 路线）；
#       本运行定位为 MD 预模拟（pilot），验证对接姿态下的动态稳定性，
#       如用于文章最终结论，可将 TFR1_PROD.mdp 的 nsteps 延长至 50 ns 后重跑。
#       平衡阶段（EM/NVT/NPT）与生产模拟阶段严格分开。
# 前置：受体为 1CX8 生物学组装 1（chains A+B），已完成加氢/去糖基（NAG）处理，
#       配体 quercetin（GAFF2）已合并进 topol.top。
# ============================================================================
set -euo pipefail

# ---- 环境 ----
module purge
module load gromacs/2021.5-cuda
export OMP_NUM_THREADS=4

cd "$SLURM_SUBMIT_DIR"
mkdir -p tfr1_md
cd tfr1_md

# 拓扑与结构文件（由体系搭建步骤生成）：topol.top / topol.tpr 等
# 若拓扑未生成，请先执行 grompp（EM 阶段）：
#   gmx grompp -f ../mdp/TFR1_EM.mdp -c TFR1_solv.gro -p topol.top -o topol.tpr

echo "=== [1/4] 能量最小化（steepest descent，平衡阶段）==="
if [ ! -f EM.cpt ]; then
    gmx mdrun -deffn ../mdp/TFR1_EM.mdp -deffn TFR1_EM -v
else
    echo "EM 已完成，跳过（如需重跑请删除 EM.cpt）"
fi

echo "=== [2/4] NVT 平衡 200 ps（约束蛋白重原子，平衡阶段）==="
if [ ! -f NVT.cpt ]; then
    gmx grompp -f ../mdp/TFR1_NVT.mdp -c EM.gro -r EM.gro -p topol.top -o topol_nvt.tpr -maxwarn 0
    gmx mdrun -deffn ../mdp/TFR1_NVT.mdp -deffn TFR1_NVT -v
else
    echo "NVT 已完成，跳过（如需重跑请删除 NVT.cpt）"
fi

echo "=== [3/4] NPT 平衡 200 ps（各向同性压力耦合，约束蛋白重原子，平衡阶段）==="
if [ ! -f NPT.cpt ]; then
    gmx grompp -f ../mdp/TFR1_NPT.mdp -c NVT.gro -r NVT.gro -t NVT.cpt -p topol.top -o topol_npt.tpr -maxwarn 0
    gmx mdrun -deffn ../mdp/TFR1_NPT.mdp -deffn TFR1_NPT -v
else
    echo "NPT 已完成，跳过（如需重跑请删除 NPT.cpt）"
fi

echo "=== [4/4] 无约束预模拟 10 ns（生产模拟阶段，pilot）==="
gmx grompp -f ../mdp/TFR1_PROD.mdp -c NPT.gro -t NPT.cpt -e NPT.edr -p topol.top -o topol_prod.tpr -maxwarn 0
# 从平衡结束状态续算；-cpt 每 60 min 存检查点，任务中断可续跑
gmx mdrun -deffn ../mdp/TFR1_PROD.mdp -deffn TFR1_PROD -cpt 60 -v

echo "TFR1 10 ns 预模拟完成。产物：TFR1_PROD.xtc / TFR1_PROD.edr"
echo "如需 50 ns 正式生产模拟：修改 mdp/TFR1_PROD.mdp 中 nsteps = 25000000 后重跑本脚本第 4 步。"
