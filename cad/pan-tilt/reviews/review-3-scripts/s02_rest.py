from common import *
import itertools
names=PRINTED+['Bearing','PanServo','TiltServo','OAKD','BusPlugs','USBplug']
M={n:to_mf(L(n)) for n in names}
for a,b in itertools.combinations(names,2):
    A,B=L(a),L(b)
    lo=np.maximum(A.bounds[0],B.bounds[0]); hi=np.minimum(A.bounds[1],B.bounds[1])
    if np.any(lo>hi+1): continue
    v=(M[a]^M[b]).volume()
    if v>1e-3:
        r=(M[a]^M[b]).bounding_box()
        print(f'{a:10s} x {b:10s} vol {v:8.3f} bbox {np.round(r.min_point if hasattr(r,"min_point") else r,2)}')
    else:
        d=mindist(A,B,step=0.4,margin=2)
        print(f'{a:10s} x {b:10s} clear  min~{d[0]:.2f} at {None if d[1] is None else np.round(d[1],1)}')
