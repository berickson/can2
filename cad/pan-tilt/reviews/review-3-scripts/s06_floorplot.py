from common import *
B=L('Base'); S=L('PanServo')
fig,axs=plt.subplots(1,3,figsize=(21,8))
for ax,z in zip(axs,[10,17,30]):
    for e in sec2d(B,[0,0,z],[0,0,1]): ax.plot(e[:,0],e[:,1],'-',color='#888')
    for zz,c in [(z,'k'),(25,'r'),(17,'b')]:
        for e in sec2d(S,[0,0,zz],[0,0,1]): ax.plot(e[:,0],e[:,1],'-',color=c,lw=0.6)
    ax.set_aspect('equal'); ax.set_title(f'Base z{z} (grey), servo z{z} black, z25 red, z17 blue'); ax.set_xlim(-40,15); ax.set_ylim(-17,17); ax.grid(True)
fig.savefig(OUT+'pan_pocket_z.png',dpi=90,bbox_inches='tight')
