from common import *
for n in PRINTED+REF:
    m=L(n)
    print(f'{n:11s} faces {len(m.faces):7d} wt {m.is_watertight} vol {m.volume:9.0f} bounds {np.round(m.bounds,2).tolist()} bodies {len(m.split(only_watertight=False)) if len(m.faces)<300000 else "?"}')
