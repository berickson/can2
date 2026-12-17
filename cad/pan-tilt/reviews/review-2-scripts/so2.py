import sys; sys.path.insert(0,'scripts')
from common import *
m=trimesh.load(OUT+'../so_base_motor_holder_so101_v1.stl')
fig,axs=plt.subplots(1,4,figsize=(24,7))
for k,z in enumerate([-15,0,20,45]):
    s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
    if s is not None:
        for e in s.discrete: axs[k].plot(e[:,0],e[:,1],'k-',lw=0.8)
    axs[k].set_aspect('equal'); axs[k].minorticks_on(); axs[k].grid(True,lw=0.3); axs[k].grid(True,which='minor',lw=0.1); axs[k].set_title(f'base_motor_holder Z={z}')
fig.savefig(OUT+'so_bmh_z.png',dpi=80,bbox_inches='tight')
