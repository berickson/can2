import sys; sys.path.insert(0,'scripts')
from common import *
for n in ['Base','BearingCap']:
    v=L(n).vertices; r=np.hypot(v[:,0],v[:,1])
    for zmin in [-4.1,0.1,10,40]:
        s=v[:,2]>zmin; k=np.argmax(np.where(s,r,0))
        print(n,'z>',zmin,'max r %.1f at'%r[k], v[k].round(1))
v=L('PanHead').vertices; r=np.hypot(v[:,0],v[:,1]); k=np.argmax(r); print('PanHead max r %.1f at'%r[k],v[k].round(1))
# tab slots
s=L('PanHead').section(plane_origin=[0,0,69.5],plane_normal=[0,0,1])
for e in s.discrete:
    c=e[:,:2].mean(0)
    if c[1]<-30: print('tab feature centroid',c.round(1),'extent',np.ptp(e[:,:2],axis=0).round(1))
