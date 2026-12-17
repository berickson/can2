import sys; sys.path.insert(0,'scripts')
from common import *
from shapely.geometry import Polygon, Point
def loops_at(n,z):
    s=L(n).section(plane_origin=[0,0,z],plane_normal=[0,0,1])
    return [] if s is None else [e[:,:2] for e in s.discrete]
def circles(n,z,rmax=6):
    out=[]
    for e in loops_at(n,z):
        c=e.mean(0); r=np.linalg.norm(e-c,axis=1)
        if r.mean()<rmax and r.std()<0.05: out.append((np.round(c,2).tolist(), round(2*r.mean(),2)))
    return out
for n,zs in [('RaceClamp',[57.3,58,58.7]),('PanHub',[54,58,60,62,64.5,66.5]),('PanHead',[67.5,68.5,69.0,69.6,70.5,71.5]),('BearingCap',[52.5,54,56,58,60,64]),('Base',[-3.5,-2.5,-1,0.5,10,30,45,50,51.5])]:
    for z in zs: print(n,z,circles(n,z))
