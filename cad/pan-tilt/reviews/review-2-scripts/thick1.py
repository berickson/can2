import sys; sys.path.insert(0,'scripts')
from common import *
n=sys.argv[1]
m=L(n) if n in PRINTED else trimesh.load(OUT+'../so_'+n+'.stl')
if len(m.faces)>200000: m=m.simplify_quadric_decimation(face_count=150000) if hasattr(m,'simplify_quadric_decimation') else m
P=[];T=[]
for s in range(4):
    p,t=thickness(m,2500,seed=s); P.append(p);T.append(t)
p=np.vstack(P);t=np.concatenate(T)
np.save(OUT+f'thick_{n}.npy',np.c_[p,t])
v=t[~np.isnan(t)]
print(f'{n:30s} p5 {np.percentile(v,5):.2f} p10 {np.percentile(v,10):.2f} p50 {np.percentile(v,50):.2f} frac<1.2 {np.mean(v<1.2)*100:.1f}% frac<0.8 {np.mean(v<0.8)*100:.1f}%')
