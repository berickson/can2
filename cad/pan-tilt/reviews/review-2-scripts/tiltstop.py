import sys; sys.path.insert(0,'scripts')
from common import *
Y=to_mf(L('Yoke')); P=to_mf(L('PanHead'))
for tilt in [46.9,47.1,47.5,-92.4,-92.6,-93.0]:
    deg=-tilt
    r=(Y.transform(np.asarray(rot_tilt(deg)[:3,:4],np.float32))^P).to_mesh()
    m=trimesh.Trimesh(r.vert_properties[:,:3],r.tri_verts)
    if len(m.faces)==0: print(tilt,'none'); continue
    c=m.centroid; lever=np.hypot(c[0],c[2]-TILT_Z)
    print(f'tilt {tilt:+.1f}: vol {m.volume:.3f} bbox {np.round(m.bounds,2).tolist()} centroid {np.round(c,2)} lever {lever:.1f} mm')
