import os
import mdtraj as md
base = r"E:/WorkBuddy/2026-11-28-23-34-51/mdlink"
for s in ["KEAP1","TFR1","SLC7A11"]:
    top=md.load(os.path.join(base,s,"04md","md.gro"))
    from mdtraj.geometry import sasa
    elems=set()
    for a in top.topology.atoms:
        sym=a.element.symbol if a.element else "None"
        elems.add(sym)
    known=set(sasa._ATOMIC_RADII.keys())
    unknown=elems-known
    print(f"{s}: elements={sorted(elems)} unknown={sorted(unknown)}")
