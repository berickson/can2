from common import *
import pickle
def pts(m,dens=0.04,seed=0):
    n=int(m.area/dens); p,fi=trimesh.sample.sample_surface(m,n,seed=seed); return np.vstack([p,m.vertices])
TS=L('TiltServo')
c=TS.triangles_center; r=np.hypot(c[:,0],c[:,2]-TILT_Z)
horn=((c[:,1]>17.05)|(c[:,1]<-17.75))&(r<10.3)
print('horn faces',horn.sum())
HornM=trimesh.Trimesh(TS.vertices,TS.faces[horn]); CaseM=trimesh.Trimesh(TS.vertices,TS.faces[~horn])
print('horn bounds',HornM.bounds)
static={'PanHead':L('PanHead'),'TiltStrap':L('TiltStrap'),'ServoCase':CaseM,'BusPlugs':L('BusPlugs')}
moving={'Yoke':L('Yoke'),'OAKDmesh':L('OAKDmesh'),'USBplug':L('USBplug'),'Horns':HornM}
SP={k:pts(v) for k,v in static.items()}; ST={k:cKDTree(v) for k,v in SP.items()}
MP={k:pts(v) for k,v in moving.items()}
res={}
angles=np.concatenate([np.arange(-95,50.1,1.0)])
for t in angles:
    T=rot_tilt(t)
    for mk,p in MP.items():
        q=p@T[:3,:3].T+T[:3,3]
        for sk,tr in ST.items():
            if mk=='Horns' and sk=='ServoCase': continue
            d,i=tr.query(q,distance_upper_bound=8)
            k=np.argmin(d)
            res[(t,mk,sk)]=(d[k],q[k],SP[sk][i[k]] if np.isfinite(d[k]) else None)
pickle.dump(res,open(OUT+'tiltsweep.pkl','wb'))
pairs=sorted(set((m,s) for _,m,s in res))
for m,s in pairs:
    inr=[(t,res[(t,m,s)][0]) for t in angles if -92<=t<=46.5]
    t0,d0=min(inr,key=lambda x:x[1])
    print(f'{m:9s} vs {s:9s}: min {d0:5.2f} at tilt {t0:+.0f}  pt {np.round(res[(t0,m,s)][1],1)} | rest {res[(0.0,m,s)][0]:.2f} | -92 {res[(-92.0,m,s)][0]:.2f} | +46 {res[(46.0,m,s)][0]:.2f} | first<0.15 outside: '
          +str([t for t in angles if res[(t,m,s)][0]<0.15][:3]+[t for t in angles if res[(t,m,s)][0]<0.15][-3:]))
