import sys; sys.path.insert(0,'scripts')
from common import *
for a in [0,90,180,60]:
    t=np.radians(a)
    for z in [53,55,57,58.5]:
        print('cap ang',a,'z',z,[round(x,2) for x in hits('BearingCap',[0,0,z],[np.cos(t),np.sin(t),0]) if x>0])
# pan clearance moving vs static
mov=['PanHead','RaceClamp','TiltStrap','TiltServo','Yoke','PanHub']
sta=['BearingCap','Base']
S={b:cKDTree(samples(L(b),0.3)) for b in sta}
Bt=cKDTree(samples(L('Bearing'),0.3))
P={a:samples(L(a),0.3) for a in mov}
for a in mov:
    best=(99,None,None,None)
    for deg in np.arange(-160,160.1,4):
        q=trimesh.transformations.transform_points(P[a],rot_pan(deg))
        for b in sta:
            d,_=S[b].query(q,distance_upper_bound=5); k=np.argmin(d)
            if d[k]<best[0]: best=(d[k],deg,b,q[k].round(1))
    print(a,'min clearance to static over ±160: %.2f at pan %+.0f vs %s at %s'%best)
q=P['PanHead']; d,_=Bt.query(q); print('PanHead to bearing min %.2f'%d.min())
