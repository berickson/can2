import sys; sys.path.insert(0,'scripts')
from common import *
UP={'Base':[0,0,1],'BearingCap':[0,0,1],'PanHead':[0,0,1],'PanHub':[0,0,-1],'RaceClamp':[0,0,-1],'TiltStrap':[0,1,0],'Yoke':[1,0,0]}
for n,u in UP.items():
    m=L(n); u=np.array(u,float)
    h=m.vertices@u; bed=h.min()
    fc=m.triangles_center@u
    dn=m.face_normals@u
    # overhang: facing down more than 45deg from vertical, not on bed (h>bed+0.05)
    for lim,name in [(-0.7072,'>45deg'),(-0.94,'>70deg (near-flat ceilings)')]:
        sel=(dn<lim)&(fc>bed+0.1)
        A=m.area_faces[sel].sum()
        print(f'{n:10s} {name:28s} area {A:7.1f} mm2')
        if sel.sum():
            sub=m.submesh([np.where(sel)[0]],append=True)
            comps=sub.split(only_watertight=False)
            comps=sorted(comps,key=lambda c:-c.area)[:8]
            for c in comps:
                if c.area<0.5: continue
                b=c.bounds
                print(f'     patch area {c.area:6.1f}  height-above-bed {c.vertices@u.min() if False else (c.vertices@u).min()-bed:5.1f}..{(c.vertices@u).max()-bed:5.1f}  bbox {np.round(b,1).tolist()}')
