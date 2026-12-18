from common import *
TS=L('TiltServo'); Y=L('Yoke')
c=TS.triangles_center; r=np.hypot(c[:,0],c[:,2]-TILT_Z)
horn=(np.abs(c[:,1])>14.45)&(r<10.05)
CaseM=trimesh.Trimesh(TS.vertices,TS.faces[~horn])
def pts(m,dens=0.02,seed=0):
    n=int(m.area/dens); p,fi=trimesh.sample.sample_surface(m,n,seed=seed); return np.vstack([p,m.vertices])
cp=pts(CaseM); cp=cp[np.abs(cp[:,1])>13]; ct=cKDTree(cp)
yp=pts(Y); yp=yp[(np.abs(yp[:,1])>15)&(np.hypot(yp[:,0],yp[:,2]-TILT_Z)<26)]
rr=np.hypot(yp[:,0],yp[:,2]-TILT_Z); th=np.degrees(np.arctan2(yp[:,2]-TILT_Z,yp[:,0]))
for t in [-92,-80,-68]:
    T=rot_tilt(t); q=yp@T[:3,:3].T+T[:3,3]
    d,i=ct.query(q,distance_upper_bound=3)
    o=np.argsort(d)[:2000]
    # group: print distinct rest locations within 0.6 of min
    sel=o[d[o]<d[o[0]]+0.4]
    print('tilt',t,'min',round(d[o[0]],2))
    seen=[]
    for k in sel:
        p=yp[k]
        if any(np.linalg.norm(p-s)<2 for s in seen): continue
        seen.append(p); print('   d %.2f yoke rest (%.1f,%.1f,%.1f) r %.2f th %.0f -> now (%.1f,%.1f,%.1f) case (%.1f,%.1f,%.1f)'%(d[k],*p,rr[k],th[k],*q[k],*cp[i[k]]))
        if len(seen)>6: break
