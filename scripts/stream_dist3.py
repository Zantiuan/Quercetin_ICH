import os, numpy as np
import mdtraj as md
from mdtraj.formats import XTCTrajectoryFile
from scipy.spatial import cKDTree
import csv

base = r"E:\WorkBuddy\2026-11-28-23-34-51\mdlink"
out = open(r"E:\WorkBuddy\2026-11-28-23-34-51\gap_dist_report.txt", "w", encoding="utf-8")

def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    out.write(s + "\n")

def read_frames(xtcfile, n):
    chunk = xtcfile.read(n)
    if chunk is None or len(chunk) == 0:
        return None
    if chunk.ndim == 2:
        return [chunk]
    return [chunk[i] for i in range(len(chunk))]

for s in ["KEAP1", "TFR1", "SLC7A11"]:
    sd = os.path.join(base, s, "04md")
    gro = os.path.join(sd, "md.gro")
    xtc = os.path.join(sd, "md.xtc")
    log("=" * 70)
    log("SYSTEM:", s)
    try:
        top = md.load(gro)
        lig_idx = top.topology.select("resname MOL")
        pro_idx = top.topology.select("protein")
        n_lig = len(lig_idx); n_pro = len(pro_idx)
        log(f"  ligand atoms={n_lig}, protein atoms={n_pro}")

        xtcfile = XTCTrajectoryFile(xtc)
        fr = read_frames(xtcfile, 1)
        xyz0 = fr[0]
        lig0 = xyz0[lig_idx]; pro0 = xyz0[pro_idx]
        tree = cKDTree(pro0)
        d = tree.query(lig0)[0]
        near = np.where(d < 6.0)[0]
        pocket_atom_idx = pro_idx[tree.query(lig0[near])[1]] if len(near) > 0 else pro_idx
        pocket_res = np.unique(top.topology.residue[pocket_atom_idx].index)
        log(f"  pocket (<6A): {len(pocket_res)} residues, {len(pocket_atom_idx)} atoms")
        xtcfile._close()

        xtcfile = XTCTrajectoryFile(xtc)
        min_dists = []; cent_dists = []
        stride = 10; fi = 0
        while True:
            frames = read_frames(xtcfile, stride)
            if frames is None:
                break
            for xyz in frames:
                if fi % stride == 0:
                    lig = xyz[lig_idx]; pk = xyz[pocket_atom_idx]
                    pt = cKDTree(pk)
                    dd = pt.query(lig)[0]
                    min_dists.append(dd.min())
                    lc = lig.mean(axis=0); pc = pk.mean(axis=0)
                    cent_dists.append(np.linalg.norm(lc - pc))
                fi += 1
        xtcfile._close()

        min_dists = np.array(min_dists); cent_dists = np.array(cent_dists)
        times = np.array([i * 100.0 for i in range(len(min_dists))])
        log(f"  [gap2] frames={len(times)} t0={times[0]:.0f} t_last={times[-1]:.0f} ps ({times[-1]/1000:.1f} ns)")
        log(f"  [gap2] ligand-pocket min dist: mean={min_dists.mean():.2f} sd={min_dists.std():.2f} min={min_dists.min():.2f} max={min_dists.max():.2f} A")
        log(f"  [gap2] lig-centroid to pocket-centroid: mean={cent_dists.mean():.2f} sd={cent_dists.std():.2f} min={cent_dists.min():.2f} max={cent_dists.max():.2f} A")

        ts = os.path.join(base, s, "04md", "analysis", "data")
        with open(os.path.join(ts, "ligand_pocket_dist.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["time_ns", "lig_pocket_min_A", "lig_centroid_pocket_centroid_A"])
            for i in range(len(times)):
                w.writerow([f"{times[i]/1000:.4f}", f"{min_dists[i]:.3f}", f"{cent_dists[i]:.3f}"])
        log("  saved ligand_pocket_dist.csv")
    except Exception as e:
        import traceback
        log("  ERROR:", repr(e))
        traceback.print_exc(file=out)

out.close()
print("DONE")
