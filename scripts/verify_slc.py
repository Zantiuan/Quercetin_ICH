import mdtraj as md
xtc=r"E:/WorkBuddy/2026-11-28-23-34-51/mdlink/SLC7A11/04md/md.xtc"
gro=r"E:/WorkBuddy/2026-11-28-23-34-51/mdlink/SLC7A11/04md/md.gro"
t=md.load(xtc, top=gro, stride=1000)
print(f"SLC7A11: n_frames(stride1000)={t.n_frames} t0={t.time[0]} t_last={t.time[-1]} ps -> full would be ~{t.n_frames*1000} frames = {t.time[-1]/1000:.0f} ns")
