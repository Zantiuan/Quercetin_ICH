"""MD 模拟结果绘图脚本（matplotlib，SCI 期刊风格）

直接读取 GROMACS 输出的 .xvg 文件，绘制：
  - 蛋白主链 RMSD / 配体 RMSD（时间序列）
  - RMSF（按残基）
  - 回转半径 Rg
  - 氢键占有率（条形图）
  - 配体-口袋中心距离（时间序列 + 分布直方图）

用法：
  python plot_md_figures.py <输出目录>
  默认读取当前目录下的 xvg 文件，按文件名前缀自动识别体系（KEAP1 / SLC7A11）。

风格：Agg 后端、300 dpi、统一字体、无顶部/右侧边框、淡网格，适配 IJMS 等期刊。
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# ----------------------------------------------------------------------------
# 全局风格（SCI 期刊统一风格）
# ----------------------------------------------------------------------------
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.linewidth": 1.0,
    "axes.labelsize": 11,
    "axes.titlesize": 11,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "grid.linestyle": "--",
    "grid.linewidth": 0.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 150,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

# 体系配色（多体系区分色，期刊友好）
COLOR_KEAP1 = "#2E86AB"   # 蓝
COLOR_SLC7A11 = "#C0392B"  # 红
COLOR_TFR1 = "#27AE60"    # 绿
SYSTEM_COLORS = {"KEAP1": COLOR_KEAP1, "SLC7A11": COLOR_SLC7A11,
                 "TFR1": COLOR_TFR1}


# ----------------------------------------------------------------------------
# xvg 解析
# ----------------------------------------------------------------------------
def read_xvg(path: Path):
    """读取 .xvg，返回 (x, y_columns, legends)。

    跳过 @ 与 # 开头的行；第一列为 x，其余各列为 y。
    尝试从 @ legend 行提取图例。
    """
    xs, cols, legends = [], [], []
    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            line = line.strip()
            if line.startswith("@"):
                # 提取 legend：@ legend "name"
                if line.startswith("@ legend") or "legend" in line.lower():
                    parts = line.split('"')
                    if len(parts) >= 2 and parts[1]:
                        legends.append(parts[1])
                continue
            if line.startswith("#") or not line:
                continue
            vals = [float(v) for v in line.split()]
            xs.append(vals[0])
            cols.append(vals[1:])
    return np.array(xs), np.array(cols), legends


def detect_system(path: Path) -> str:
    """根据文件名判断体系。"""
    name = path.stem.upper()
    if "SLC7A11" in name:
        return "SLC7A11"
    if "TFR1" in name or "TFRC" in name:
        return "TFR1"
    if "KEAP1" in name:
        return "KEAP1"
    return "UNKNOWN"


# ----------------------------------------------------------------------------
# 绘图函数
# ----------------------------------------------------------------------------
def plot_timeseries(ax, xvg_path, ylabel, title, color, legend_prefix=""):
    """绘制时间序列 xvg（单列或多列）。"""
    x, cols, legends = read_xvg(xvg_path)
    if cols.size == 0:
        ax.set_visible(False)
        return
    n_cols = cols.shape[1]
    for i in range(n_cols):
        col = cols[:, i]
        label = legends[i] if i < len(legends) and legends[i] else legend_prefix
        ax.plot(x, col, color=color if n_cols == 1 else None,
                linewidth=1.4, alpha=0.9, label=label)
    ax.set_xlabel("Time (ps)")
    ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title)
    if n_cols > 0 and len(legends) > 0:
        ax.legend(frameon=False, loc="best")


def plot_rmsf(ax, xvg_path, title, color):
    """绘制 RMSF（x 为残基编号）。"""
    x, cols, legends = read_xvg(xvg_path)
    if cols.size == 0:
        ax.set_visible(False)
        return
    col = cols[:, 0]
    ax.plot(x, col, color=color, linewidth=1.2, alpha=0.9)
    ax.set_xlabel("Residue number")
    ax.set_ylabel("RMSF (nm)")
    if title:
        ax.set_title(title)


def plot_hbond_occupancy(ax, xvg_path, title, color):
    """绘制氢键占有率条形图（x 为氢键编号，y 为占有率 %）。"""
    x, cols, _ = read_xvg(xvg_path)
    if cols.size == 0:
        ax.set_visible(False)
        return
    occ = cols[:, 0]
    ax.bar(x, occ, width=0.7, color=color, alpha=0.85, edgecolor="black",
           linewidth=0.4)
    ax.set_xlabel("Hydrogen bond index")
    ax.set_ylabel("Occupancy (%)")
    if title:
        ax.set_title(title)
    ax.set_ylim(0, 105)


def plot_distance_hist(ax, xvg_path, title, color):
    """绘制配体-口袋距离分布直方图。"""
    x, cols, _ = read_xvg(xvg_path)
    if cols.size == 0:
        ax.set_visible(False)
        return
    d = cols[:, 0]
    ax.hist(d, bins=40, color=color, alpha=0.8, edgecolor="black",
            linewidth=0.4)
    ax.set_xlabel("Ligand–pocket center distance (nm)")
    ax.set_ylabel("Frequency")
    if title:
        ax.set_title(title)


# ----------------------------------------------------------------------------
# 主流程
# ----------------------------------------------------------------------------
def main():
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    if not out_dir.is_dir():
        raise SystemExit(f"目录不存在: {out_dir}")

    systems = [s for s in SYSTEM_COLORS if any(
        out_dir.glob(f"*{s}*.xvg"))]
    if not systems:
        print("未找到任何体系 xvg 文件，退出。")
        return

    for sysname in systems:
        color = SYSTEM_COLORS[sysname]
        print(f"\n=== 处理体系：{sysname} ===")
        f = lambda name: out_dir / f"{sysname}_{name}.xvg"

        # ---------- 图 1：RMSD + Rg + 距离（时间序列，2x2） ----------
        fig, axes = plt.subplots(2, 2, figsize=(9, 7))
        fig.suptitle(f"MD convergence analysis — {sysname}",
                     fontsize=12, fontweight="bold")

        axes[0, 0].set_visible(True)
        if f("rmsd_backbone").exists():
            plot_timeseries(axes[0, 0], f("rmsd_backbone"),
                            "Backbone RMSD (nm)",
                            f"{sysname} backbone RMSD", color)
        if f("rmsd_ligand").exists():
            plot_timeseries(axes[0, 1], f("rmsd_ligand"),
                            "Ligand RMSD (nm)",
                            f"{sysname} ligand RMSD", color)
        if f("rg").exists():
            plot_timeseries(axes[1, 0], f("rg"),
                            "Radius of gyration (nm)",
                            f"{sysname} Rg", color)
        if f("lig_pocket_dist").exists():
            plot_timeseries(axes[1, 1], f("lig_pocket_dist"),
                            "Ligand–pocket distance (nm)",
                            f"{sysname} ligand–pocket distance", color)
        fig.tight_layout(rect=[0, 0, 1, 0.96])
        out1 = out_dir / f"fig_md_convergence_{sysname}.png"
        fig.savefig(out1)
        plt.close(fig)
        print("  saved:", out1)

        # ---------- 图 2：RMSF + 氢键占有率 + 距离分布 ----------
        fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
        fig.suptitle(f"MD dynamic analysis — {sysname}",
                     fontsize=12, fontweight="bold")
        if f("rmsf").exists():
            plot_rmsf(axes[0], f("rmsf"),
                      f"{sysname} RMSF", color)
        if f("hbond_occ").exists():
            plot_hbond_occupancy(axes[1], f("hbond_occ"),
                                 f"{sysname} H-bond occupancy", color)
        if f("lig_pocket_dist_hist").exists():
            plot_distance_hist(axes[2], f("lig_pocket_dist_hist"),
                               f"{sysname} ligand–pocket distance distribution",
                               color)
        fig.tight_layout(rect=[0, 0, 1, 0.94])
        out2 = out_dir / f"fig_md_dynamics_{sysname}.png"
        fig.savefig(out2)
        plt.close(fig)
        print("  saved:", out2)

    print("\n全部绘图完成。")


if __name__ == "__main__":
    import sys
    main()
