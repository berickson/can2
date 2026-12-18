from common import *
TS=L('TiltServo'); Y=L('Yoke')
c=TS.triangles_center; r=np.hypot(c[:,0],c[:,2]-TILT_Z)
horn=(np.abs(c[:,1])>14.45)&(r<10.05)
CaseM=trimesh.Trimesh(TS.vertices,TS.faces[~horn])
def pts(m,dens=0.02,seed=0):
    n=int(m.area/dens); p,fi=trimesh.sample.sample_surface(m,n,seed=seed); return np.vstack([p,m.vertices])
cp=pts(CaseM); cp=cp[np.abs(cp[:,1])>13]; ct=cKDTree(cp)
bp=pts(L('BusPlugs'),0.01); bt=cKDTree(bp)
yp=pts(Y); yp=yp[(np.abs(yp[:,1])>15)&(np.hypot(yp[:,0],yp[:,2]-TILT_Z)<26)]
rr=np.hypot(yp[:,0],yp[:,2]-TILT_Z); th=np.degrees(np.arctan2(yp[:,2]-TILT_Z,yp[:,0]))
lip=(rr>10.0)&(rr<11.9)&(np.abs(yp[:,1])<18.69)&(np.abs(yp[:,1])>16.8)
print('lip pts',lip.sum(),'theta range',th[lip].min(),th[lip].max())
for lo in [5,30,40]:
    keep=~(lip&((th<lo)|(th>180-lo)))
    q0=yp[keep]
    mc=(9,0);mb=(9,0)
    for t in np.arange(-92,46.51,1):
        T=rot_tilt(t); q=q0@T[:3,:3].T+T[:3,3]
        d,_=ct.query(q,distance_upper_bound=5); d2,_=bt.query(q,distance_upper_bound=5)
        if d.min()<mc[0]: mc=(d.min(),t)
        if d2.min()<mb[0]: mb=(d2.min(),t)
    print(f'lip span {lo}-{180-lo}: yoke-case min {mc[0]:.2f} at {mc[1]}, yoke-plugs min {mb[0]:.2f} at {mb[1]}')
