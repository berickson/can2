import sys; sys.path.insert(0,'scripts')
from common import *
import glob
rows=[]
for n in PRINTED:
    m=L(n); p,t=thickness(m,15000)
    np.save(OUT+f'thick_{n}.npy',np.c_[p,t])
    v=t[~np.isnan(t)]
    print(f'{n:12s} p5 {np.percentile(v,5):.2f} p10 {np.percentile(v,10):.2f} p50 {np.percentile(v,50):.2f}  frac<1.2mm {np.mean(v<1.2)*100:.1f}%  frac<0.8 {np.mean(v<0.8)*100:.1f}%')
for n in ['motor_holder_so101_wrist_v1','base_motor_holder_so101_v1','wrist_roll_pitch_so101_v2','rotation_pitch_so101_v1','upper_arm_so101_v1']:
    m=trimesh.load(OUT+'../so_'+n+'.stl'); p,t=thickness(m,15000); v=t[~np.isnan(t)]
    print(f'SO {n:30s} p5 {np.percentile(v,5):.2f} p10 {np.percentile(v,10):.2f} p50 {np.percentile(v,50):.2f} frac<1.2 {np.mean(v<1.2)*100:.1f}%')
