# -*- coding: utf-8 -*-
"""用 HPC 返回的真实 100-ns MD 数据重绘 Fig4（SCI 六联图）。"""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = r"E:/2026年3月工作/投稿/槲皮素 生信稿件/执子之手_槲皮素三体系_图件与报告"
SYS = {"SLC7A11": "#0072B2", "KEAP1": "#D55E00", "TFR1": "#009E73"}
ORDER = ["SLC7A11", "KEAP1", "TFR1"]
OUT = r"E:/WorkBuddy/2026-11-28-23-34-51/论文图表/Fig4_md_simulation.png"


def load(sys_name, fname):
    with open(f"{BASE}/{sys_name}/返回数据/{fname}", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def to_nm(a):
    return np.array(a) / 10.0


data = {}
for s in ORDER:
    rmsd = load(s, "rmsd.csv")
    rg = load(s, "rg.csv")
    hb = load(s, "hbnum.csv")
    rmsf = load(s, "rmsf.csv")
    hbp = load(s, "hb_pairs.csv")
    data[s] = {
        "t": np.array([float(r["time_ns"]) for r in rmsd]),
        "rmsd_bb": to_nm([float(r["rmsd_backbone_A"]) for r in rmsd]),
        "rmsd_lig": to_nm([float(r["rmsd_ligand_A"]) for r in rmsd]),
        "rg": to_nm([float(r["Rg_A"]) for r in rg]),
        "hb": np.array([float(r["n_hbond"]) for r in hb]),
        "rmsf_res": np.array([int(r["resid"]) for r in rmsf]),
        "rmsf": to_nm([float(r["rmsf_A"]) for r in rmsf]),
        "hb_pairs": hbp,
    }

fig, axes = plt.subplots(3, 2, figsize=(10.0, 12.0),
                         gridspec_kw={"hspace": 0.32, "wspace": 0.22})
axes = axes.ravel()

# ---------------- (A) backbone RMSD ----------------
ax = axes[0]
for s in ORDER:
    d = data[s]
    ax.plot(d["t"], d["rmsd_bb"], color=SYS[s], lw=1.1, label=s)
    ax.axhline(d["rmsd_bb"].mean(), color=SYS[s], lw=0.7, ls="--", alpha=0.55)
ax.set_xlabel("Time (ns)")
ax.set_ylabel("Backbone RMSD (nm)")
ax.set_title("(A)", loc="left", fontweight="bold", fontsize=11)
ax.legend(fontsize=8, frameon=False, loc="upper right")
ax.set_xlim(0, 100)
ax.grid(alpha=0.25, lw=0.5)

# ---------------- (B) ligand RMSD ----------------
ax = axes[1]
for s in ORDER:
    d = data[s]
    ax.plot(d["t"], d["rmsd_lig"], color=SYS[s], lw=1.1, label=s)
ax.set_xlabel("Time (ns)")
ax.set_ylabel("Ligand RMSD (nm)")
ax.set_title("(B)", loc="left", fontweight="bold", fontsize=11)
ax.legend(fontsize=8, frameon=False, loc="upper right")
ax.set_xlim(0, 100)
ax.grid(alpha=0.25, lw=0.5)

# ---------------- (C) Rg ----------------
ax = axes[2]
for s in ORDER:
    d = data[s]
    ax.plot(d["t"], d["rg"], color=SYS[s], lw=1.1, label=s)
    ax.axhline(d["rg"].mean(), color=SYS[s], lw=0.7, ls="--", alpha=0.55)
ax.set_xlabel("Time (ns)")
ax.set_ylabel("Radius of gyration (nm)")
ax.set_title("(C)", loc="left", fontweight="bold", fontsize=11)
ax.legend(fontsize=8, frameon=False, loc="center right")
ax.set_xlim(0, 100)
ax.grid(alpha=0.25, lw=0.5)

# ---------------- (D) H-bonds per frame ----------------
ax = axes[3]
for s in ORDER:
    d = data[s]
    ax.plot(d["t"], d["hb"], color=SYS[s], lw=0.9, alpha=0.75, label=s)
    ax.axhline(d["hb"].mean(), color=SYS[s], lw=0.9, ls="--", label=f"{s} mean")
ax.set_xlabel("Time (ns)")
ax.set_ylabel("Protein–ligand H-bonds (per frame)")
ax.set_title("(D)", loc="left", fontweight="bold", fontsize=11)
ax.legend(fontsize=7.5, frameon=False, loc="lower left", ncol=2)
ax.set_xlim(0, 100)
ax.grid(alpha=0.25, lw=0.5)

# ---------------- (E) RMSF ----------------
ax = axes[4]
for s in ["SLC7A11", "KEAP1"]:
    d = data[s]
    ax.plot(d["rmsf_res"], d["rmsf"], color=SYS[s], lw=1.1, label=s)
d = data["TFR1"]
half = len(d["rmsf_res"]) // 2
ax.plot(d["rmsf_res"][:half], d["rmsf"][:half], color=SYS["TFR1"],
        lw=1.0, alpha=0.75, label="TFR1 chain A")
ax.plot(d["rmsf_res"][half:] - half, d["rmsf"][half:], color=SYS["TFR1"],
        lw=1.0, alpha=0.75, ls="--", label="TFR1 chain B")
ax.set_xlabel("Residue number")
ax.set_ylabel("RMSF (nm)")
ax.set_title("(E)", loc="left", fontweight="bold", fontsize=11)
ax.legend(fontsize=8, frameon=False, loc="upper right")
ax.grid(alpha=0.25, lw=0.5)

# ---------------- (F) H-bond pair occupancy ----------------
ax = axes[5]
import re

def short_label(pair):
    # 去掉中文字符，仅保留 ASCII 原子/残基标注
    asci = pair.replace("→", "->")
    asci = re.sub(r"[^\x00-\x7F]", "", asci).strip()
    asci = asci.replace("->", "→")
    asci = re.sub(r"MOL\d+:", "", asci)
    return asci

pair_data = []
for s in ORDER:
    pairs = sorted(data[s]["hb_pairs"], key=lambda r: float(r["occupancy_percent"]),
                   reverse=True)[:3]
    for p in pairs:
        pair_data.append((short_label(p["pair"]), float(p["occupancy_percent"]), s))

pair_data.sort(key=lambda x: x[1])
labels = [d[0] for d in pair_data]
vals = [d[1] for d in pair_data]
cols = [SYS[d[2]] for d in pair_data]
bars = ax.barh(labels, vals, color=cols, height=0.62)
for b, v in zip(bars, vals):
    ax.text(v + 0.8, b.get_y() + b.get_height() / 2, f"{v:.1f}%",
            va="center", fontsize=8)
ax.set_xlabel("Hydrogen-bond occupancy (%)")
ax.set_title("(F)", loc="left", fontweight="bold", fontsize=11)
ax.set_xlim(0, max(vals) * 1.18)
ax.grid(axis="x", alpha=0.25, lw=0.5)
handles = [plt.Rectangle((0, 0), 1, 1, color=SYS[s]) for s in ORDER]
ax.legend(handles, ORDER, fontsize=8, frameon=False, loc="lower right")
ax.tick_params(axis="y", labelsize=8)

fig.suptitle("100-ns MD production simulations of the quercetin–SLC7A11, "
             "KEAP1 and TFR1 complexes", fontsize=12, fontweight="bold", y=0.985)
fig.savefig(OUT, dpi=300, bbox_inches="tight")
print("saved:", OUT)

# 打印校验数值
for s in ORDER:
    d = data[s]
    print(f"{s}: bb_rmsd_mean={d['rmsd_bb'].mean():.3f} nm "
          f"(SD {d['rmsd_bb'].std():.3f}), "
          f"lig_rmsd_mean={d['rmsd_lig'].mean():.3f} nm, "
          f"rg_mean={d['rg'].mean():.3f} nm, "
          f"hb_mean={d['hb'].mean():.2f}")
