import os, sys, numpy as np
import mdtraj as md
from mdtraj.formats import XTCTrajectoryFile
from mdtraj.geometry import sasa as _sasa
import csv

for _sym in ["VS", "None"]:
    if _sym not in _sasa._ATOMIC_RADII:
        _sasa._ATOMIC_RADII[_sym] = 0.14

def fix(x):
    return np.where(x < 0, 0.0, x)

base = r"E:\WorkBuddy\2026-11-28-23-34-51\mdlink"
s = sys.argv[1]
stride = int(sys.argv[2]) if len(sys.argv) > 2 else 100
sd = os.path.join(base, s, "04md")
gro = os.path.join(sd, "md.gro")
xtc = os.path.join(sd, "md.xtc")
print("SYSTEM:", s, "stride=", stride)

top = md.load(gro)
lig_idx = top.topology.select("resname MOL")
pro_idx = top.topology.select("protein")
com_idx = np.concatenate([pro_idx, lig_idx])
print(f"  protein={len(pro_idx)} ligand={len(lig_idx)} complex(pro+lig)={len(com_idx)}")

# subset topologies: ligand-only, protein-only, complex(protein+ligand)
lig_top = top.topology.subset(lig_idx)
pro_top = top.topology.subset(pro_idx)
com_top = top.topology.subset(com_idx)

xf = XTCTrajectoryFile(xtc)
lig_free = []; pro_free = []; lig_comp = []; pro_comp = []; com_sasa = []; times = []
fi = 0
while True:
    r = xf.read(1)
    if r is None or len(r[0]) == 0:
        break
    xyz = r[0][0]; tm = r[1][0]
    if fi % stride == 0:
        # free ligand (no protein, no solvent)
        t_lig = md.Trajectory(xyz[lig_idx][None, :, :], lig_top)
        t_lig.unitcell_lengths = None; t_lig.unitcell_angles = None
        s_lig_free = fix(_sasa.shrake_rupley(t_lig, mode='atom', n_sphere_points=92).sum())
        # free protein (no ligand, no solvent)
        t_pro = md.Trajectory(xyz[pro_idx][None, :, :], pro_top)
        t_pro.unitcell_lengths = None; t_pro.unitcell_angles = None
        s_pro_free = fix(_sasa.shrake_rupley(t_pro, mode='atom', n_sphere_points=92).sum())
        # complex (protein + ligand only, no solvent): in-complex SASA
        t_com = md.Trajectory(xyz[com_idx][None, :, :], com_top)
        t_com.unitcell_lengths = None; t_com.unitcell_angles = None
        n_lig = len(lig_idx)
        s_lig_comp = fix(_sasa.shrake_rupley(t_com, mode='atom', atom_indices=np.arange(n_lig), n_sphere_points=92).sum())
        s_pro_comp = fix(_sasa.shrake_rupley(t_com, mode='atom', atom_indices=np.arange(n_lig, n_lig + len(pro_idx)), n_sphere_points=92).sum())
        s_com = fix(_sasa.shrake_rupley(t_com, mode='atom', n_sphere_points=92).sum())
        lig_free.append(s_lig_free); pro_free.append(s_pro_free)
        lig_comp.append(s_lig_comp); pro_comp.append(s_pro_comp)
        com_sasa.append(s_com); times.append(tm)
        del t_lig, t_pro, t_com
    fi += 1
xf.close()

lig_free = np.array(lig_free) * 100; pro_free = np.array(pro_free) * 100
lig_comp = np.array(lig_comp) * 100; pro_comp = np.array(pro_comp) * 100
com_sasa = np.array(com_sasa) * 100; times = np.array(times)
dSASA = pro_free + lig_free - com_sasa
lig_buried = lig_free - lig_comp

print(f"  frames={len(times)} t_last={times[-1]:.0f} ps ({times[-1]/1000:.1f} ns)")
print(f"  [gap4] ligand free SASA: mean={lig_free.mean():.1f} sd={lig_free.std():.1f} A2")
print(f"  [gap4] ligand in-complex SASA: mean={lig_comp.mean():.1f} sd={lig_comp.std():.1f} A2")
print(f"  [gap4] ligand buried SASA: mean={lig_buried.mean():.1f} sd={lig_buried.std():.1f} A2")
print(f"  [gap4] protein free SASA: mean={pro_free.mean():.1f} sd={pro_free.std():.1f} A2")
print(f"  [gap4] protein in-complex SASA: mean={pro_comp.mean():.1f} sd={pro_comp.std():.1f} A2")
print(f"  [gap4] complex SASA: mean={com_sasa.mean():.1f} sd={com_sasa.std():.1f} A2")
print(f"  [gap4] dSASA (free-complex): mean={dSASA.mean():.1f} sd={dSASA.std():.1f} A2")

ts = os.path.join(base, s, "04md", "analysis", "data")
with open(os.path.join(ts, "sasa.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["time_ns", "lig_free_A2", "lig_complex_A2", "lig_buried_A2", "pro_free_A2", "pro_complex_A2", "complex_A2", "dSASA_A2"])
    for i in range(len(times)):
        w.writerow([f"{times[i]/1000:.4f}", f"{lig_free[i]:.2f}", f"{lig_comp[i]:.2f}", f"{lig_buried[i]:.2f}", f"{pro_free[i]:.2f}", f"{pro_comp[i]:.2f}", f"{com_sasa[i]:.2f}", f"{dSASA[i]:.2f}"])
print("  saved sasa.csv")
print("DONE")
