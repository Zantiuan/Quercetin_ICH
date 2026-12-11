import os, sys, numpy as np
import mdtraj as md
from mdtraj.geometry import sasa as _sasa
import csv

base = r"E:\WorkBuddy\2026-11-28-23-34-51\mdlink"
s = sys.argv[1]
stride = int(sys.argv[2]) if len(sys.argv) > 2 else 100
sd = os.path.join(base, s, "04md")
gro = os.path.join(sd, "md.gro")
xtc = os.path.join(sd, "md.xtc")
print("SYSTEM:", s, "stride=", stride)

t = md.load(xtc, top=gro, stride=stride)
print(f"  loaded n_frames={t.n_frames} n_atoms={t.n_atoms}")
pro_sel = t.topology.select("protein")
lig_sel = t.topology.select("resname MOL")
com_sel = np.concatenate([pro_sel, lig_sel])
print(f"  protein={len(pro_sel)} ligand={len(lig_sel)} complex={len(com_sel)}")

for _sym in ["VS", "None"]:
    if _sym not in _sasa._ATOMIC_RADII:
        _sasa._ATOMIC_RADII[_sym] = 0.14

sasa_pro = _sasa.shrake_rupley(t, mode='atom', atom_indices=pro_sel, n_sphere_points=92).sum(axis=1)
sasa_lig = _sasa.shrake_rupley(t, mode='atom', atom_indices=lig_sel, n_sphere_points=92).sum(axis=1)
sasa_com = _sasa.shrake_rupley(t, mode='atom', atom_indices=com_sel, n_sphere_points=92).sum(axis=1)
buried = sasa_pro + sasa_lig - sasa_com

print(f"  [gap4] SASA protein: mean={sasa_pro.mean():.1f} sd={sasa_pro.std():.1f} min={sasa_pro.min():.1f} max={sasa_pro.max():.1f} A2")
print(f"  [gap4] SASA ligand: mean={sasa_lig.mean():.1f} sd={sasa_lig.std():.1f} min={sasa_lig.min():.1f} max={sasa_lig.max():.1f} A2")
print(f"  [gap4] SASA complex: mean={sasa_com.mean():.1f} sd={sasa_com.std():.1f} A2")
print(f"  [gap4] buried SASA: mean={buried.mean():.1f} sd={buried.std():.1f} A2")

ts = os.path.join(base, s, "04md", "analysis", "data")
with open(os.path.join(ts, "sasa.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["time_ns", "sasa_protein_A2", "sasa_ligand_A2", "sasa_complex_A2", "buried_A2"])
    for i in range(t.n_frames):
        w.writerow([f"{t.time[i]/1000:.4f}", f"{sasa_pro[i]:.2f}", f"{sasa_lig[i]:.2f}", f"{sasa_com[i]:.2f}", f"{buried[i]:.2f}"])
print("  saved sasa.csv")
print("DONE")
