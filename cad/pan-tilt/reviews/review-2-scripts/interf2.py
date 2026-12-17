import sys; sys.path.insert(0,'scripts')
from common import *
def pieces(a,b):
    r=(to_mf(L(a))^to_mf(L(b))).to_mesh()
    m=trimesh.Trimesh(r.vert_properties[:,:3],r.tri_verts)
    for c in m.split(only_watertight=False):
        if abs(c.volume)>0.05: print(f'  {a}x{b}: vol {abs(c.volume):.2f} bbox {np.round(c.bounds,2).tolist()} ext {np.round(c.extents,2).tolist()}')
pieces('TiltStrap','TiltServo')
pieces('Yoke','OAKD')
