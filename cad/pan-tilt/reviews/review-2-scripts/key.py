import sys; sys.path.insert(0,'scripts')
from common import *
from shapely.geometry import Polygon
from shapely import affinity
def region(n,z):
    s=L(n).section(plane_origin=[0,0,z],plane_normal=[0,0,1])
    ps=[Polygon(e[:,:2]).buffer(0) for e in s.discrete]
    out=ps[0]
    for p in ps[1:]: out=out.symmetric_difference(p)
    return out
for n,z in [('PanHub',66.8),('PanHub',66.2),('PanHead',67.2),('PanHead',68.5)]:
    r=region(n,z).intersection(Polygon([(-16.6,-16.6),(16.6,-16.6),(16.6,16.6),(-16.6,16.6)]))
    for a in [90,180,270]:
        d=r.symmetric_difference(affinity.rotate(r,a,origin=(0,0))).area
        print(n,z,'rot',a,'mismatch area %.2f mm2'%d)
# hub-to-horn: horn hole pattern symmetric too
