from common import *
TS=L('TiltServo'); Y=L('Yoke')
c=TS.triangles_center; r=np.hypot(c[:,0],c[:,2]-TILT_Z)
horn=(np.abs(c[:,1])>14.45)&(r<10.05)
CaseM=trimesh.Trimesh(TS.vertices,TS.faces[~horn])
def pts(m,dens=0.02,seed=0):
    n=int(m.area/dens); p,fi=trimesh.sample.sample_surface(m,n,seed=seed); return np.vstack([p,m.vertices])
cp=pts(CaseM); cp=cp[np.abs(cp[:,1])>13]; ct=cKDTree(cp)
yp=pts(Y); yp=yp[(np.abs(yp[:,1])>15)&(np.hypot(yp[:,0],yp[:,2]-TILT_Z)<26)]
bp=pts(L('BusPlugs'),0.01); bt=cKDTree(bp)
best=(9,None); bestb=(9,None)
for t in np.arange(-92,46.51,0.5):
    T=rot_tilt(t); q=yp@T[:3,:3].T+T[:3,3]
    d,i=ct.query(q,distance_upper_bound=5); k=np.argmin(d)
    if d[k]<best[0]: best=(d[k],t,q[k],cp[i[k]],yp[k])
    d2,i2=bt.query(q,distance_upper_bound=5); k2=np.argmin(d2)
    if d2[k2]<bestb[0]: bestb=(d2[k2],t,q[k2],bp[i2[k2]],yp[k2])
    if t in (-92,-80,-60,-30,0,30,46): print('tilt',t,'yoke-case',round(d[k],2),np.round(q[k],1),' yoke-plugs',round(d2[k2],2),np.round(q[k2],1),'yoke pt at rest',np.round(yp[k2],1))
print('MIN yoke-case',np.round(best[0],2),'tilt',best[1],'at',np.round(best[2],1),'case pt',np.round(best[3],1),'yoke rest pt',np.round(best[4],1))
print('MIN yoke-plugs',np.round(bestb[0],2),'tilt',bestb[1],'at',np.round(bestb[2],1),'plug pt',np.round(bestb[3],1),'yoke rest pt',np.round(bestb[4],1))
