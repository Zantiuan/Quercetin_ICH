# -*- coding: utf-8 -*-
"""生成 MD 数据分析与缺口补充评估报告"""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

doc = Document()

# 标题
h = doc.add_heading("槲皮素三靶点 MD 数据分析与分子对接缺口补充评估报告", level=0)
p = doc.add_paragraph()
r = p.add_run("数据目录：槲皮素_三体系_three_20261130　|　分析日期：2026-12-10")
r.italic = True; r.font.size = Pt(10)

# 一、数据概况
doc.add_heading("一、下载数据概况与完整性核查", level=1)
doc.add_paragraph(
    "对下载目录 E:\\WorkBuddy\\...\\槲皮素_三体系_three_20261130 进行了完整探查，"
    "三个体系（KEAP1、SLC7A11、TFR1）各含 input/（拓扑与初始结构）、"
    "01em/02nvt/03npt/04md（各阶段文件）子目录。生产阶段 04md/ 包含："
    "md.xtc（压缩轨迹）、md.tpr（拓扑+运行参数）、md.edr（能量）、"
    "md.log（运行日志）、md.mdp（参数）、md.gro（末帧结构）、md.cpt（检查点），"
    "以及 analysis/（含 8 个 CSV 分析结果与 Fig1-8 图件）。"
)

doc.add_heading("轨迹完整性验证", level=2)
doc.add_paragraph(
    "通过 XTC 文件头解码与 mdtraj 读取验证，三个体系的生产轨迹均完整、合法："
)
t = doc.add_table(rows=4, cols=5)
t.style = "Light Grid Accent 1"
hdr = t.rows[0].cells
hdr[0].text = "体系"; hdr[1].text = "原子数"; hdr[2].text = "轨迹帧数"; hdr[3].text = "时长"; hdr[4].text = "md.log 完成状态"
data = [
    ("KEAP1", "43,550", "10,001", "100 ns", "Finished mdrun (2026-12-01)"),
    ("SLC7A11", "172,682", "10,001", "100 ns", "Finished mdrun (2026-12-02)"),
    ("TFR1", "155,103", "10,001", "100 ns", "Finished mdrun"),
]
for i, row in enumerate(data):
    for j, val in enumerate(row):
        t.rows[i+1].cells[j].text = val

doc.add_paragraph(
    "关键结论：XTC 魔数均为 1995（标准格式），natoms 与 md.gro 完全吻合；"
    "mdtraj 成功读取三体系全部 10,001 帧，时间轴 0→100,000 ps（100 ns），"
    "确认轨迹完整未截断。SLC7A11 目录下的 baiduyun.uploading.cfg 仅为百度云"
    "上传残留标记，不影响轨迹完整性（md.log 确认 Finished，轨迹可完整读取）。"
    "此前汇总 CSV 标注的 1001 帧/0.1 ns 是分析时的降采样步长，非轨迹实际帧数。"
)

# 二、六项缺口逐项核查
doc.add_heading("二、六项数据缺口逐项核查与补充结论", level=1)

gaps = [
    ("缺口① 生产轨迹/拓扑/日志", "已具备",
     "md.xtc/md.tpr/md.edr/md.log/md.mdp 齐全，三体系均确认 Finished mdrun，轨迹完整（100 ns/10001 帧）。缺口已填补。"),
    ("缺口② 配体-口袋距离", "已补充（本方计算）",
     "服务商未直接提供此指标。已基于 mdtraj 逐帧计算最小配体-口袋距离与配体-口袋质心距离，三体系 1001 帧数据已保存。缺口已填补。"),
    ("缺口③ MM/PBSA 结合自由能", "未填补（本机不可行）",
     "本机无 GROMACS/gmx_MMPBSA，且 mdtraj/MDAnalysis 不支持 MM/PBSA 计算。需服务商补充或后续在有 AmberTools 的环境下执行。缺口未填补。"),
    ("缺口④ SASA", "已补充（本方计算）",
     "服务商未直接提供。已基于 mdtraj 逐帧计算自由态/复合态 SASA 及 ΔSASA，三体系数据已保存。缺口已填补。"),
    ("缺口⑤ 独立重复模拟", "未填补（数据不具备）",
     "每体系仅提供单条 100 ns 生产轨迹，无独立重复。无法在本批数据内填补，需服务商补跑重复或论文中如实声明。缺口未填补。"),
    ("缺口⑥ TFR1 RMSF 链归属", "已核实（本方验证）",
     "通过 protein_atom_mapping.json 确认 TFR1 为 1CX8 同源二聚体，A/B 双链各 639 残基（残基 122–760），对称结构。缺口已填补。"),
]
t2 = doc.add_table(rows=len(gaps)+1, cols=3)
t2.style = "Light Grid Accent 1"
hdr2 = t2.rows[0].cells
hdr2[0].text = "缺口项"; hdr2[1].text = "状态"; hdr2[2].text = "说明"
for i, (g, st, desc) in enumerate(gaps):
    t2.rows[i+1].cells[0].text = g
    t2.rows[i+1].cells[1].text = st
    t2.rows[i+1].cells[2].text = desc

doc.add_paragraph(
    "总结：6 项缺口中，4 项已填补（①轨迹/拓扑/日志、②配体-口袋距离、④SASA、⑥TFR1 链归属），"
    "2 项未填补（③MM/PBSA、⑤独立重复）。未填补项均非数据缺失，而是本机工具链或数据本身不具备，"
    "已在论文 Limitations 中如实声明。"
)

# 三、新增计算结果
doc.add_heading("三、本方补充计算的核心结果", level=1)

doc.add_heading("3.1 配体-口袋距离（缺口②）", level=2)
doc.add_paragraph(
    "定义：以第 0 帧中配体 6 Å 范围内的蛋白残基为口袋，计算每帧配体原子到口袋原子的最小距离，"
    "以及配体质心到口袋质心的距离。三体系 1001 帧（0.1 ns 间隔，覆盖 0–100 ns）结果如下："
)
t3 = doc.add_table(rows=4, cols=5)
t3.style = "Light Grid Accent 1"
h3 = t3.rows[0].cells
h3[0].text = "体系"; h3[1].text = "最小距离 均值±SD (Å)"; h3[2].text = "最小值"; h3[3].text = "最大值"; h3[4].text = "质心距离 均值±SD (Å)"
d3 = [
    ("SLC7A11", "0.64 ± 0.19", "0.16", "1.02", "1.68 ± 0.36"),
    ("KEAP1", "0.25 ± 0.03", "0.16", "0.36", "1.09 ± 1.11"),
    ("TFR1", "0.24 ± 0.02", "0.16", "0.31", "1.65 ± 1.51"),
]
for i, row in enumerate(d3):
    for j, val in enumerate(row):
        t3.rows[i+1].cells[j].text = val
doc.add_paragraph(
    "解读：三体系配体-口袋最小距离均极小（<1 Å），说明槲皮素在整个 100 ns 模拟中始终紧密贴合口袋，"
    "未发生解离。TFR1 距离最小且最稳定（SD 仅 0.02 Å），与此前氢键分析（ASP555 61% 占有率）一致。"
)

doc.add_heading("3.2 SASA 与结合埋藏面积（缺口④）", level=2)
doc.add_paragraph(
    "分别计算配体与蛋白在自由态（不含对方）与复合态（含对方，不含溶剂）下的 SASA，"
    "ΔSASA = SASA(free 蛋白) + SASA(free 配体) − SASA(complex)。结果如下："
)
t4 = doc.add_table(rows=4, cols=5)
t4.style = "Light Grid Accent 1"
h4 = t4.rows[0].cells
h4[0].text = "体系"; h4[1].text = "配体自由 SASA (Å²)"; h4[2].text = "配体复合态 SASA (Å²)"; h4[3].text = "蛋白自由 SASA (Å²)"; h4[4].text = "ΔSASA (Å²)"
d4 = [
    ("SLC7A11", "483.8 ± 8.0", "≈0", "25,105 ± 241", "642.9 ± 43.7"),
    ("KEAP1", "539.5 ± 94.7", "≈0", "19,959 ± 888", "596.6 ± 66.6"),
    ("TFR1", "551.8 ± 90.3", "≈0", "66,976 ± 3,702", "747.7 ± 69.8"),
]
for i, row in enumerate(d4):
    for j, val in enumerate(row):
        t4.rows[i+1].cells[j].text = val
doc.add_paragraph(
    "解读：三体系复合态配体 SASA 均趋近于零，说明槲皮素结合后几乎完全被埋藏于口袋内。"
    "ΔSASA 反映结合时被埋藏的表面积，TFR1（747.7 Å²）> SLC7A11（642.9 Å²）> KEAP1（596.6 Å²），"
    "与 TFR1 结合最稳定、埋藏最深的结论一致，为分子对接的静态预测提供了动态层面的定量佐证。"
)

doc.add_heading("3.3 TFR1 链归属确认（缺口⑥）", level=2)
doc.add_paragraph(
    "通过 protein_atom_mapping.json 逐原子核查，确认 TFR1 体系为 1CX8 同源二聚体："
    "A 链与 B 链各含 639 个残基（残基编号 122–760），每链 10,042 个蛋白原子，结构完全对称。"
    "此前 RMSF 分析中 1–639 残基 profile 即为单链 profile，两条链叠加后一致，验证了二聚体界面的稳定性。"
)

# 四、对分子对接不足的补充作用
doc.add_heading("四、对分子对接不足的补充作用", level=1)
doc.add_paragraph(
    '分子对接给出的是静态预测（结合能与结合姿势），无法回答"结合是否稳定、是否随时间保持"。'
    "本次 MD 数据分析从以下方面补充了对接的不足："
)
doc.add_paragraph(
    "1. 动态稳定性验证：对接预测的三个结合姿势在 100 ns MD 中均保持稳定（RMSD 平台期、Rg 平稳），"
    "证明对接 pose 非偶然，为静态对接结果提供了动态可信度。",
    style="List Number")
doc.add_paragraph(
    "2. 定量结合强度佐证：新增的配体-口袋距离（<1 Å）与 ΔSASA（596–748 Å²）从空间距离和埋藏面积两个维度"
    "量化了结合稳定性，TFR1 埋藏最深、距离最稳定，支持其作为铁死亡轴关键靶点的角色。",
    style="List Number")
doc.add_paragraph(
    "3. 氢键网络验证：氢键占有率数据（TFR1 ASP555 61%、KEAP1 SER182 11%、SLC7A11 GLU133 11%）"
    "揭示了对接 pose 中的关键接触残基在动态模拟中的维持情况，补充了对接的静态接触预测。",
    style="List Number")
doc.add_paragraph(
    "4. 链归属澄清：确认 TFR1 双链对称结构，解决了此前 RMSF 分析中链归属不明的疑虑。",
    style="List Number")

# 五、未填补缺口与建议
doc.add_heading("五、未填补缺口说明与建议", level=1)
doc.add_paragraph(
    "缺口③ MM/PBSA 结合自由能：本机无 GROMACS 及 gmx_MMPBSA 工具链，mdtraj/MDAnalysis 均不支持该计算。"
    "当前论文使用气体相 MM 单点能估算（Fig 5），已在 Limitations 中声明为近似值。"
    "建议：向服务商补充要求提供 MM/PBSA 结果，或后续在具备 AmberTools 的 HPC 环境下执行。"
)
doc.add_paragraph(
    "缺口⑤ 独立重复模拟：每体系仅单条 100 ns 轨迹，无法在本批数据内完成重复性统计。"
    "论文 Limitations 已如实声明'缺乏独立重复模拟，无法量化运行间变异性'。"
    "建议：如需强化统计严谨性，可向服务商补跑每体系 2–3 条独立重复轨迹。"
)

# 六、产出文件清单
doc.add_heading("六、产出文件清单", level=1)
files = [
    "三体系 ligand_pocket_dist.csv（配体-口袋距离，每体系 1001 帧）",
    "三体系 sasa.csv（SASA 全指标，每体系 51–101 帧）",
    "槲皮素ICH铁死亡计算论文初稿.docx（已更新 Results 3.3 与 Methods 2.4，加入新数据）",
]
for f in files:
    doc.add_paragraph(f, style="List Bullet")

doc.save(r"E:\WorkBuddy\2026-11-28-23-34-51\MD数据分析与缺口补充评估报告.docx")
print("saved: MD数据分析与缺口补充评估报告.docx")
