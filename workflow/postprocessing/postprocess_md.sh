#!/bin/bash
# ============================================================================
# MD 轨迹后处理全套 gmx 命令
# 适用：KEAP1（50 ns）与 SLC7A11（100 ns）生产模拟轨迹
# 用法：bash postprocess_md.sh <体系名>
#   体系名取 KEAP1 或 SLC7A11
# 所有分析均基于生产模拟轨迹（*_PROD.xtc），不使用平衡阶段轨迹。
# ============================================================================
set -euo pipefail

SYS="${1:?请传入体系名：KEAP1 或 SLC7A11}"
TRAJ="${SYS}_PROD.xtc"
TPR="topol_prod.tpr"
EDR="${SYS}_PROD.edr"

echo "后处理体系：${SYS}，轨迹：${TRAJ}"

# ----------------------------------------------------------------------------
# 0. 构建索引文件（一次性，手动交互完成；或用 -n 直接引用已有组）
#    需要包含：
#      - 蛋白主链组（Backbone，用于 RMSD/RMSF）
#      - 配体组（LIG）
#      - 口袋残基组（Pocket，对接时确定的接触残基）
#    示例（非交互方式，组名按实际索引调整）：
#      gmx make_ndx -f ${TRAJ} -s ${TPR} -o index_${SYS}.ndx
#      # 交互中：keep 1 | Protein  -> 重命名为 Backbone
#      #          keep 配体原子    -> 重命名为 LIG
#      #          keep 口袋残基    -> 重命名为 Pocket
# ----------------------------------------------------------------------------

# ============================================================================
# 1. RMSD：蛋白主链 + 配体，分开计算
# ============================================================================
echo "=== [1] RMSD ==="
# 蛋白主链 RMSD（以第一帧为参考，-fit rot+trans 仅做刚体叠合）
gmx rms -f ${TRAJ} -s ${TPR} -n index_${SYS}.ndx \
    -fit rot+trans -o rmsd_backbone_${SYS}.xvg

# 配体 RMSD（配体原子，-fit rot+trans 叠合后计算）
gmx rms -f ${TRAJ} -s ${TPR} -n index_${SYS}.ndx \
    -select 'group "LIG"' -fit rot+trans -o rmsd_ligand_${SYS}.xvg

# ============================================================================
# 2. RMSF：蛋白残基涨落（按残基输出）
# ============================================================================
echo "=== [2] RMSF ==="
gmx rmsf -f ${TRAJ} -s ${TPR} -n index_${SYS}.ndx \
    -res -o rmsf_${SYS}.xvg

# ============================================================================
# 3. 回转半径 Rg（蛋白整体，反映紧凑性/折叠状态）
# ============================================================================
echo "=== [3] Rg ==="
gmx gyrate -f ${TRAJ} -s ${TPR} -n index_${SYS}.ndx \
    -o rg_${SYS}.xvg

# ============================================================================
# 4. 氢键占有率：蛋白-配体间氢键
#    -occ 输出每个氢键的占有率（%），-dl 输出距离
# ============================================================================
echo "=== [4] 蛋白-配体氢键 ==="
gmx hbond -f ${TRAJ} -s ${TPR} -n index_${SYS}.ndx \
    -a -occ -o hbond_occ_${SYS}.xvg -oh hbond_detail_${SYS}.xvg

# ============================================================================
# 5. 配体到口袋中心距离的时间序列
#    口袋中心 = 口袋残基组（Pocket）几何中心；配体质心 = LIG 质心
#    输出配体质心到口袋中心的距离随时间变化
# ============================================================================
echo "=== [5] 配体-口袋中心距离 ==="
gmx distance -f ${TRAJ} -s ${TPR} -n index_${SYS}.ndx \
    -select 'com of group "Pocket" + com of group "LIG"' \
    -oxg lig_pocket_dist_${SYS}.xvg

# ============================================================================
# 6. 补充（可选，按审稿需求添加）：
# ============================================================================
# 6a. 配体在口袋内的驻留：配体质心到口袋中心距离的分布直方图
gmx distance -f ${TRAJ} -s ${TPR} -n index_${SYS}.ndx \
    -select 'com of group "Pocket" + com of group "LIG"' \
    -o lig_pocket_dist_${SYS}_hist.xvg -binwidth 0.05

# 6b. 蛋白-配体接触（配体 2.5 nm 内的蛋白残基，用于验证结合位点稳定性）
gmx contacts -f ${TRAJ} -s ${TPR} -n index_${SYS}.ndx \
    -select 'group "LIG" within 0.5 of group "Protein"' \
    -o contacts_${SYS}.xvg

# 6c. SASA（膜体系可选：蛋白脂质暴露面，验证跨膜区完整性）
gmx sasa -f ${TRAJ} -s ${TPR} -n index_${SYS}.ndx \
    -select 'group "Protein"' -o sasa_${SYS}.xvg

# 6d. 膜体系专用：脂质密度剖面（验证膜完整性，仅 SLC7A11）
if [ "${SYS}" = "SLC7A11" ]; then
    gmx density -f ${TRAJ} -s ${TPR} -n index_${SYS}.ndx \
        -sl 999 -o density_${SYS}.xvg
fi

echo "后处理完成。产物 xvg 文件："
ls -1 ${SYS}*.xvg
echo "请用 md_workflow/plot_md_figures.py 绘制论文图。"
