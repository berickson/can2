import sys; sys.path.insert(0,'scripts')
from common import *
for n in ['motor_holder_so101_wrist_v1','wrist_roll_pitch_so101_v2','base_motor_holder_so101_v1']:
    m=trimesh.load(OUT+'../so_'+n+'.stl'); c=m.bounds.mean(0)
    fig,axs=plt.subplots(1,3,figsize=(18,7))
    for k,(nrm,ai) in enumerate([([1,0,0],(1,2)),([0,1,0],(0,2)),([0,0,1],(0,1))]):
        s=m.section(plane_origin=c,plane_normal=nrm)
        if s is not None:
            for e in s.discrete: axs[k].plot(e[:,ai[0]],e[:,ai[1]],'k-',lw=0.8)
        axs[k].set_aspect('equal'); axs[k].grid(True,lw=0.3); axs[k].minorticks_on(); axs[k].grid(True,which='minor',lw=0.1); axs[k].set_title(f'{n} n={nrm} at {np.round(c,1)}')
    fig.savefig(OUT+f'so_{n}.png',dpi=90,bbox_inches='tight'); plt.close(fig)
