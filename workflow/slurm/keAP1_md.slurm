#!/bin/bash
#SBATCH --job-name=KEAP1_MD
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=120:00:00
#SBATCH --output=KEAP1_MD_%j.out
#SBATCH --error=KEAP1_MD_%j.err
#
# ============================================================================
# 体系① Quercetin + KEAP1（7K2N, chain A）MD 全流程
# 阶段：EM -> NVT(200 ps) -> NPT(200 ps) -> 生产模拟(50 ns)
# 说明：平衡阶段（EM/NVT/NPT）与生产模拟阶段严格分开；
#       生产模拟为无约束运行，报告中所有指标均基于生产模拟轨迹。
# ============================================================================
set -euo pipefail

# ---- 环境 ----
module purge
module load gromacs/2021.5-cuda
export OMP_NUM_THREADS=4

cd "$SLURM_SUBMIT_DIR"
mkdir -p keAP1_md
cd keAP1_md

# 拓扑与结构文件（由体系搭建步骤生成）：topol.top / topol.tpr 等
# 若拓扑未生成，请先执行 grompp（EM 阶段）：
#   gmx grompp -f ../mdp/KEAP1_EM.mdp -c keAP1_solv.gro -p topol.top -o topol.tpr

echo "=== [1/4] 能量最小化（steepest descent，平衡阶段）==="
if [ ! -f EM.cpt ]; then
    gmx mdrun -deffn ../mdp/KEAP1_EM.mdp -deffn KEAP1_EM -v
else
    echo "EM 已完成，跳过（如需重跑请删除 EM.cpt）"
fi

echo "=== [2/4] NVT 平衡 200 ps（约束蛋白重原子，平衡阶段）==="
if [ ! -f NVT.cpt ]; then
    gmx grompp -f ../mdp/KEAP1_NVT.mdp -c EM.gro -r EM.gro -p topol.top -o topol_nvt.tpr -maxwarn 0
    gmx mdrun -deffn ../mdp/KEAP1_NVT.mdp -deffn KEAP1_NVT -v
else
    echo "NVT 已完成，跳过（如需重跑请删除 NVT.cpt）"
fi

echo "=== [3/4] NPT 平衡 200 ps（约束蛋白重原子，平衡阶段）==="
if [ ! -f NPT.cpt ]; then
    gmx grompp -f ../mdp/KEAP1_NPT.mdp -c NVT.gro -r NVT.gro -t NVT.cpt -p topol.top -o topol_npt.tpr -maxwarn 0
    gmx mdrun -deffn ../mdp/KEAP1_NPT.mdp -deffn KEAP1_NPT -v
else
    echo "NPT 已完成，跳过（如需重跑请删除 NPT.cpt）"
fi

echo "=== [4/4] 无约束生产模拟 50 ns（生产模拟阶段）==="
gmx grompp -f ../mdp/KEAP1_PROD.mdp -c NPT.gro -t NPT.cpt -e NPT.edr -p topol.top -o topol_prod.tpr -maxwarn 0
# 从平衡结束状态续算；-cpt 每 60 min 存检查点，任务中断可续跑
gmx mdrun -deffn ../mdp/KEAP1_PROD.mdp -deffn KEAP1_PROD -cpt 60 -v

echo "KEAP1 50 ns 生产模拟完成。产物：KEAP1_PROD.xtc / KEAP1_PROD.edr"
