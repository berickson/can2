import sys; sys.path.insert(0,'scripts')
from common import *
for n in PRINTED+REF:
    m=L(n)
    print(f"{n:11s} faces={len(m.faces):7d} wt={m.is_watertight} vol={m.volume/1000:8.2f}cm3 bodies={len(m.split(only_watertight=False)) if len(m.faces)<400000 else '?'} bbox={np.round(m.bounds,2).tolist()}")
