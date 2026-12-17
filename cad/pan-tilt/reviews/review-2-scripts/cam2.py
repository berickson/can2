import sys; sys.path.insert(0,'scripts')
from common import *
from shapely.geometry import Polygon
s=L('Yoke').section(plane_origin=[-19.5,0,0],plane_normal=[1,0,0])
for e in s.discrete:
    q=e[:,[1,2]]; c=q.mean(0); r=np.linalg.norm(q-c,axis=1)
    if r.mean()<6: print('back plate hole centre',np.round(c,2),'dia %.2f std %.3f'%(2*r.mean(),r.std()))
print('back plate X hits at y=0,z=150', hits('Yoke',[0,0,150],[1,0,0]))
print('back plate cbore? x hits at y=4.5,z=159.6', hits('Yoke',[0,4.5,159.6],[1,0,0]),' y=3.6',hits('Yoke',[0,3.6,159.6],[1,0,0]))
for z in [137,141,145,150,155]:
    print('z',z,'sleeve Y',hits('Yoke',[0,0,z],[0,1,0]),' cam(mesh) Y',[round(v,2) for v in hits('OAKDmesh',[0,0,z],[0,1,0])][:2]+[round(v,2) for v in hits('OAKDmesh',[0,0,z],[0,1,0])][-2:])
    print('      sleeve X at y=0',hits('Yoke',[0,0,z],[1,0,0]),' cam X',[round(v,2) for v in hits('OAKDmesh',[0,0,z],[1,0,0])])
print('OAKD box mass est: centroid', L('OAKD').centroid.round(1), 'yoke centroid', L('Yoke').centroid.round(1), 'yoke vol', L('Yoke').volume)
