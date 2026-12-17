import sys; sys.path.insert(0,'scripts')
from common import *
fig,ax=plt.subplots(figsize=(8,6))
for n in ['PanHub','RaceClamp','Bearing','BearingCap','PanServo']:
    for e in sec2d(L(n),[0,0,0],[0,1,0]):
        ax.plot(e[:,0],e[:,1],'-',color=COL[n],lw=1)
    ax.plot([],[],color=COL[n],label=n)
# M2 pan head (ISO 7045 dk 4.0 k 1.6) and shank
ax.add_patch(plt.Rectangle((12.4-2.0,57-1.6),4.0,1.6,fc='red',alpha=0.4,label='M2 pan head Ø4.0 (ISO 7045)'))
ax.add_patch(plt.Rectangle((12.4-1.75,57-1.3),3.5,1.3,fc='none',ec='m',ls='--',label='M2 button head Ø3.5 (ISO 7380)'))
ax.add_patch(plt.Rectangle((12.4-1.0,57),2.0,6,fc='gray',alpha=0.4,label='M2x6 shank'))
ax.set_xlim(6,24); ax.set_ylim(50,68); ax.set_aspect('equal'); ax.grid(True,lw=0.3); ax.minorticks_on(); ax.grid(True,which='minor',lw=0.1)
ax.legend(fontsize=7,loc='upper left'); ax.set_title('Y=0 section through race-clamp screw at (12.4, 0): head vs hub spigot r=11.0')
fig.savefig(OUT+'fig_clamp_head.png',dpi=120,bbox_inches='tight')
