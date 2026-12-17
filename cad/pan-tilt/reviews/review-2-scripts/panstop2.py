import sys; sys.path.insert(0,'scripts')
from common import *
from shapely.geometry import Polygon
from shapely.ops import unary_union
def rz_section(n, ang):
    a=np.radians(ang); normal=[-np.sin(a),np.cos(a),0]; d=np.array([np.cos(a),np.sin(a),0])
    s=L(n).section(plane_origin=[0,0,0],plane_normal=normal)
    polys=[]
    for e in s.discrete:
        r=e@d; z=e[:,2]
        if r.mean()>0 and len(e)>3: polys.append(Polygon(np.c_[r,z]).buffer(0))
    # combine by symmetric difference to get holes right
    out=polys[0]
    for p in polys[1:]: out=out.symmetric_difference(p)
    return out
for la,ta in [(69.9,-129.9),(50.1,-110.1)]:
    lug=rz_section('RaceClamp',la); tooth=rz_section('BearingCap',ta)
    lug_low=lug.intersection(Polygon([(0,40),(40,40),(40,57),(0,57)]))
    ov=lug.intersection(tooth)
    print(f'lug face {la}: lug sect area {lug.area:.1f}, below ring {lug_low.area:.1f} bounds {np.round(lug_low.bounds,2)}; tooth face {ta} bounds {np.round(tooth.intersection(Polygon([(0,50),(20.5,50),(20.5,60),(0,60)])).bounds,2)}; overlap area {ov.area:.1f} bounds {np.round(ov.bounds,2)}, centroid {np.round(ov.centroid.coords[0],2)}')
# lug root section (horizontal at Z just below ring)
for z in [56.9,56.0,55.0,54.0]:
    s=L('RaceClamp').section(plane_origin=[0,0,z],plane_normal=[0,0,1])
    ps=[Polygon(e[:,:2]).buffer(0) for e in s.discrete]
    for p in ps:
        c=p.centroid
        if np.hypot(c.x,c.y)>12.5 and p.area<100: print('lug Z',z,'area %.1f'%p.area,'bounds',np.round(p.bounds,2))
