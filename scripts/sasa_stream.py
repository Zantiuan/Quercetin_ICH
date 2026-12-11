import os, sys, numpy as np
import mdtraj as md
from mdtraj.formats import XTCTrajectoryFile
from mdtraj.geometry import sasa as _sasa
import csv

base = r"E:\WorkBuddy\2026-11-28-23-34-51\mdlink"
s = sys.argv[1]
stride = int(sys.argv[2]) if len(sys.argv) > 2 else 10
sd = os.path.join(base, s, "04md")
gro = os.path.join(sd, "md.gro")
xtc = os.path.join(sd, "md.xtc")
print("SYSTEM:", s, "stride=", stride)

top = md.load(gro)
pro_sel = top.topology.select("protein")
lig_sel = top.topology.select("resname MOL")
com_sel = np.concatenate([pro_sel, lig_sel])  # protein+ligand for buried SASA
n_pro = len(pro_sel); n_lig = len(lig_sel); n_com=len(com_sel)
print(f"  protein atoms={n_pro}, ligand atoms={n_lig}, complex(pro+lig)={n_com}")

# patch radii for virtual-site / unknown elements
for _sym in ["VS", "None"]:
    if _sym not in _sasa._ATOMIC_RADII:
        _sasa._ATOMIC_RADII[_sym] = 0.14

xf = XTCTrajectoryFile(xtc)
pro_vals=[]; lig_vals=[]; com_vals=[]; times=[]
fi=0
while True:
    r = xf.read(1)
    if r is None or len(r[0])==0:
        break
    xyz = r[0][0]
    tm = r[1][0]
    if fi % stride == 0:
        # build single-frame trajectory
        t1 = md.Trajectory(xyz[None,:,:], top.topology)
        sap = _sasa.shrake_rupley(t1, mode='atom', atom_indices=pro_sel, n_sphere_points=92).sum()
        sal = _sasa.shrake_rupley(t1, mode='atom', atom_indices=lig_sel, n_sphere_points=92).sum()
        sac = _sasa.shrake_rupley(t1, mode='atom', atom_indices=com_sel, n_sphere_points=92).sum()
        pro_vals.append(sap); lig_vals.append(sal); com_vals.append(sac); times.append(tm)
        del t1
    fi += 1
xf.close()

pro_vals=np.array(pro_vals); lig_vals=np.array(lig_vals); com_vals=np.array(com_vals); times=np.array(times)
buried = pro_vals + lig_vals - com_vals
print(f"  frames={len(times)} t_last={times[-1]:.0f} ps ({times[-1]/1000:.1f} ns)")
print(f"  [gap4] SASA protein: mean={pro_vals.mean():.1f} sd={pro_vals.std():.1f} A2")
print(f"  [gap4] SASA ligand: mean={lig_vals.mean():.1f} sd={lig_vals.std():.1f} A2")
print(f"  [gap4] SASA complex: mean={com_vals.mean():.1f} sd={com_vals.std():.1f} A2")
print(f"  [gap4] buried SASA: mean={buried.mean():.1f} sd={buried.std():.1f} A2")

ts = os.path.join(base, s, "04md", "analysis", "data")
with open(os.path.join(ts, "sasa.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["time_ns", "sasa_protein_A2", "sasa_ligand_A2", "sasa_complex_A2", "buried_A2"])
    for i in range(len(times)):
        w.writerow([f"{times[i]/1000:.4f}", f"{pro_vals[i]:.2f}", f"{lig_vals[i]:.2f}", f"{com_vals[i]:.2f}", f"{buried[i]:.2f}"])
print("  saved sasa.csv")
print("DONE")
