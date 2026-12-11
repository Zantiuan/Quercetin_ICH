import os, numpy as np, csv
base = r"E:/WorkBuddy/2026-11-28-23-34-51/mdlink"
for s in ["KEAP1","TFR1"]:
    p=os.path.join(base,s,"04md","analysis","data","ligand_pocket_dist.csv")
    if not os.path.exists(p): 
        print(s,"no csv"); continue
    r=list(csv.DictReader(open(p)))
    mn=np.array([float(x["lig_pocket_min_A"]) for x in r])
    cc=np.array([float(x["lig_centroid_pocket_centroid_A"]) for x in r])
    print(f"{s}: min_dist mean={mn.mean():.3f} sd={mn.std():.3f} min={mn.min():.3f} max={mn.max():.3f} A | centroid mean={cc.mean():.3f} sd={cc.std():.3f} min={cc.min():.3f} max={cc.max():.3f} A | frames={len(r)}")
