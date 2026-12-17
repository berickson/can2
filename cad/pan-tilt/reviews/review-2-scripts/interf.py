import sys; sys.path.insert(0,'scripts')
from common import *
N=[n for n in PRINTED+REF if n!='OAKDmesh']
M={n:to_mf(L(n)) for n in N}
for i,a in enumerate(N):
    for b in N[i+1:]:
        v=(M[a]^M[b]).volume()
        if v>1e-4: print(f'{a} x {b}: {v:.3f} mm3')
# clearance of yoke to tilt servo excluding horn region (r>10.6 from tilt axis or |y|<17)
p=samples(L('Yoke'),0.3); t=cKDTree(samples(L('TiltServo'),0.3))
for deg in np.arange(-46.8,92.4,2):
    q=trimesh.transformations.transform_points(p,rot_tilt(deg))
    d,_=t.query(q)
    r=np.hypot(q[:,0],q[:,2]-TILT_Z)
    # exclude points that are near the horn faces (rotate back: use original coords)
    r0=np.hypot(p[:,0],p[:,2]-TILT_Z)
    mask=r0>10.8
    k=np.argmin(np.where(mask,d,99))
    if d[k]<1.5: print('tilt %+.1f yoke-servo(case) %.2f at %s'%(-deg,d[k],q[k].round(1)))
