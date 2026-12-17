import sys; sys.path.insert(0,'scripts')
from common import *
from shapely.geometry import Polygon
def hole_circles(n, x, ax_i=(1,2)):
    s=L(n).section(plane_origin=[x,0,0],plane_normal=[1,0,0])
    out=[]
    for e in s.discrete:
        q=e[:,list(ax_i)]; c=q.mean(0); r=np.linalg.norm(q-c,axis=1)
        if r.mean()<3 and r.std()<0.06: out.append((np.round(c,3).tolist(), round(2*r.mean(),3)))
    return out
for x in [13.5,15,17,18.5]:
    print('PanHead X',x,hole_circles('PanHead',x))
for x in [19.5,21,22]:
    print('Strap X',x,hole_circles('TiltStrap',x))
print('strap leg bottom at y=0,x=15',hits('TiltStrap',[15,0,0],[0,0,1]),'panhead',hits('PanHead',[15,0,0],[0,0,1]))
print('strap flange bottom x=20.5',hits('TiltStrap',[20.5,0,0],[0,0,1]))
print('strap cap z at x=0,y=0',hits('TiltStrap',[0,0,0],[0,0,1]), 'at x=3',hits('TiltStrap',[3,0,0],[0,0,1]))
print('strap leg X extents z=100',hits('TiltStrap',[0,0,100],[1,0,0]))
print('strap y extents', L('TiltStrap').bounds)
# strap cross-section consistency along Y
for y in [-16,-10,0,10,16]:
    s=L('TiltStrap').section(plane_origin=[0,y,0],plane_normal=[0,1,0]); print('strap Y',y,'section area %.1f'%sum(Polygon(e[:,[0,2]]).area for e in s.discrete))
