#!/bin/bash
#SBATCH --job-name=SLC7A11_MD
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=240:00:00
#SBATCH --output=SLC7A11_MD_%j.out
#SBATCH --error=SLC7A11_MD_%j.err
#
# ============================================================================
# 体系② Quercetin + SLC7A11（7P9U, chain B，跨膜转运蛋白）MD 全流程
# 阶段：EM -> NVT(200 ps) -> NPT(200 ps, 半各向异性) -> 生产模拟(100 ns)
# 说明：平衡阶段（EM/NVT/NPT）与生产模拟阶段严格分开；
#       生产模拟为无约束运行，报告中所有指标均基于生产模拟轨迹。
# 前置：先运行 membrane_setup/build_slc7a11_membrane.sh 完成膜体系搭建，
#       并将配体 quercetin（GAFF2 参数化）合并进 topol.top。
# ============================================================================
set -euo pipefail

# ---- 环境 ----
module purge
module load gromacs/2021.5-cuda
export OMP_NUM_THREADS=4

cd "$SLURM_SUBMIT_DIR"
mkdir -p slc7a11_md
cd slc7a11_md

# 拓扑与结构文件（由膜体系搭建步骤生成）：topol.top / topol.tpr 等
# 若拓扑未生成，请先执行 grompp（EM 阶段）：
#   gmx grompp -f ../mdp/SLC7A11_EM.mdp -c slc7a11_ions.gro -p topol.top -o topol.tpr

echo "=== [1/4] 能量最小化（steepest descent，平衡阶段）==="
if [ ! -f EM.cpt ]; then
    gmx mdrun -deffn ../mdp/SLC7A11_EM.mdp -deffn SLC7A11_EM -v
else
    echo "EM 已完成，跳过（如需重跑请删除 EM.cpt）"
fi

echo "=== [2/4] NVT 平衡 200 ps（约束蛋白重原子，平衡阶段）==="
if [ ! -f NVT.cpt ]; then
    gmx grompp -f ../mdp/SLC7A11_NVT.mdp -c EM.gro -r EM.gro -p topol.top -o topol_nvt.tpr -maxwarn 0
    gmx mdrun -deffn ../mdp/SLC7A11_NVT.mdp -deffn SLC7A11_NVT -v
else
    echo "NVT 已完成，跳过（如需重跑请删除 NVT.cpt）"
fi

echo "=== [3/4] NPT 平衡 200 ps（半各向异性压力耦合，约束蛋白重原子，平衡阶段）==="
if [ ! -f NPT.cpt ]; then
    # 膜体系：NPT 前先创建上下叶压力参考组（若膜搭建脚本未生成）
    if [ ! -f leaflet.ndx ]; then
        gmx make_ndx -f slc7a11_ions.gro -o leaflet.ndx <<'EOF'
# 交互式选择：将膜脂与蛋白按 z 坐标分为上下两组
# 例如：1 | Protein_Leaflet1 与 Protein_Leaflet2（具体组名以 make_ndx 输出为准）
EOF
    fi
    gmx grompp -f ../mdp/SLC7A11_NPT.mdp -c NVT.gro -r NVT.gro -t NVT.cpt -n leaflet.ndx -p topol.top -o topol_npt.tpr -maxwarn 0
    gmx mdrun -deffn ../mdp/SLC7A11_NPT.mdp -deffn SLC7A11_NPT -v
else
    echo "NPT 已完成，跳过（如需重跑请删除 NPT.cpt）"
fi

echo "=== [4/4] 无约束生产模拟 100 ns（生产模拟阶段）==="
gmx grompp -f ../mdp/SLC7A11_PROD.mdp -c NPT.gro -t NPT.cpt -e NPT.edr -n leaflet.ndx -p topol.top -o topol_prod.tpr -maxwarn 0
# 从平衡结束状态续算；-cpt 每 120 min 存检查点，任务中断可续跑
gmx mdrun -deffn ../mdp/SLC7A11_PROD.mdp -deffn SLC7A11_PROD -cpt 120 -v

echo "SLC7A11 100 ns 生产模拟完成。产物：SLC7A11_PROD.xtc / SLC7A11_PROD.edr"
