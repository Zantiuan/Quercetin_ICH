#!/bin/bash
# ============================================================================
# SLC7A11（PDB 7P9U, chain B）跨膜体系搭建脚本
# 目标：构建 Quercetin + SLC7A11 + POPC 磷脂双分子层 + TIP3P 水 + 0.15 M NaCl
#
# 流程：
#   1. 从 7P9U 提取 chain B，加氢、质子化状态检查
#   2. 确定跨膜区（TM helix），将蛋白沿 z 轴（膜法向）取向
#   3. gmx membrane 构建 POPC 双层，插入蛋白（-d 0 居中）
#   4. 加溶剂、中和、加 0.15 M NaCl
#   5. 生成位置约束文件 posrestr.itp（蛋白重原子）
#
# 依赖：GROMACS 2021.5+、PDB 处理工具（pdb2gmx 自带）、VMD/PyMOL（可选，人工检查取向）
# 运行前请先 cd 到工作目录，并按需修改下方路径。
# ============================================================================
set -euo pipefail

# ---------- 0. 路径与参数 ----------
WORKDIR="${1:-$(pwd)}"
PDB_ID="7P9U"
CHAIN="B"
LIPID="POPC"              # 磷脂类型
DENSITY="1.1"             # gmx membrane 的脂质面密度（分子/nm^2，POPC 推荐 ~1.1）
MEMB_HEIGHT="4.0"         # 膜在 z 方向的厚度估计（nm），用于 gmx membrane -z
WATER_DIST="1.0"          # 蛋白到盒子边缘的最小水层厚度（nm）
ION_CONC="0.15"           # NaCl 浓度（M）

cd "$WORKDIR"
mkdir -p slc7a11_setup
cd slc7a11_setup

echo "[1/6] 提取 ${PDB_ID} chain ${CHAIN} 并准备蛋白结构..."
# 用 PyMOL 或 VMD 提取 chain B（若已手动准备好可跳过）：
#   pymol -cq -c "fetch ${PDB_ID}; select chain ${CHAIN}; save slc7a11_chainB.pdb, chain ${CHAIN}"
# 用 pdb2gmx 加氢并赋 amber99sb-ildn 力场（配体先不加入，后续用 pdb2gmx -p 或单独处理）
gmx pdb2gmx -f slc7a11_chainB.pdb -i protein.top -o slc7a11.gro \
    -ff amber99sb-ildn.ff -water tip3p -ignh

echo "[2/6] 检查并调整蛋白取向（跨膜区沿 z 轴）..."
# 跨膜蛋白必须沿 z 轴取向，否则 gmx membrane 插入会失败。
# 方法一（推荐）：用 PPM/OPM 数据库预测跨膜取向，得到取向后的 PDB：
#   ppm_server -i slc7a11_chainB.pdb -o slc7a11_oriented.pdb
#   然后重新执行 pdb2gmx。
# 方法二：用 VMD/PyMOL 按已知 TM helix 方向旋转蛋白，使 TM 轴与 z 轴平行。
# 方法三：gmx membrane 本身对 z 向长度有要求，若不确定取向，
#         可先用 gmx orient 生成候选取向并人工检查。
gmx orient -f slc7a11.gro -o slc7a11_oriented.gro
# 注意：gmx orient 仅作辅助；请务必用 PPM/OPM 结果确认最终取向后再继续。

echo "[3/6] 用 gmx membrane 构建 POPC 双层并插入蛋白..."
# gmx membrane 在蛋白周围沉积脂质，形成双层并包裹跨膜区
gmx membrane -f slc7a11_oriented.gro \
    -o slc7a11_membrane.gro \
    -ff amber99sb-ildn.ff \
    -l ${LIPID} \
    -density ${DENSITY} \
    -z ${MEMB_HEIGHT} \
    -d 0 \
    -center

echo "[4/6] 加溶剂（TIP3P）..."
gmx solvate -cp slc7a11_membrane.gro -cs spc216.gro -o slc7a11_solv.gro -p topol.top

echo "[5/6] 中和电荷并添加 ${ION_CONC} M NaCl..."
gmx genion -neutral -ci index.ndx -cs spc216.gro \
    -p topol.top -o slc7a11_ions.gro \
    -pname NA -nname CL -conc ${ION_CONC}

echo "[6/6] 生成蛋白重原子位置约束文件 posrestr.itp..."
# -fc 1000 1000 1000 kJ mol-1 nm-2，仅约束蛋白重原子（排除 H）
gmx genrestr -f slc7a11_ions.gro -o posrestr.itp \
    -fc 1000 1000 1000 -n index.ndx <<'EOF'
# 在交互式索引中选择 "Protein" 组（排除 Protein_H），回车确认
Protein
EOF

echo "搭建完成。产物："
echo "  slc7a11_ions.gro    —— 用于 grompp 的最终结构"
echo "  topol.top           —— 拓扑（需追加配体 quercetin 的 itp 与 POSRES 条件包含）"
echo "  posrestr.itp        —— 蛋白重原子位置约束（NVT/NPT 平衡用）"
echo ""
echo "下一步："
echo "  1. 将配体 quercetin 放入对接姿态（用 acpype/gmx pdb2gmx 参数化 GAFF2），"
echo "     合并进 topol.top（[molecules] 中加入 LIG 1，并 #include lig.itp）"
echo "  2. 在 topol.top 中加入："
echo "       #ifdef POSRES"
echo "       #include \"posrestr.itp\""
echo "       #endif"
echo "  3. gmx grompp -f ../mdp/SLC7A11_EM.mdp -c slc7a11_ions.gro -p topol.top -o topol.tpr"
echo "     gmx mdrun -deffn ../mdp/SLC7A11_EM.mdp"
echo "  4. 依次执行 NVT(200ps) -> NPT(200ps) -> 生产模拟(100 ns)"
