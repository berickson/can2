from common import *
B=L('Base'); S=L('PanServo')
fig,axs=plt.subplots(1,3,figsize=(18,6))
for ax,z in zip(axs,[-2,8,17.5]):
    for e in sec2d(B,[0,0,z],[0,0,1]): ax.plot(e[:,0],e[:,1],'-',color='k',lw=0.8)
    for e in sec2d(S,[0,0,18.6],[0,0,1]): ax.plot(e[:,0],e[:,1],'-',color='r',lw=0.5)
    ax.set_aspect('equal'); ax.set_xlim(-38,12); ax.set_ylim(-16,16); ax.grid(True); ax.minorticks_on(); ax.grid(True,which='minor',lw=0.2); ax.set_title(f'Base z={z} (black), servo z18.6 (red)')
fig.savefig(OUT+'base_cols.png',dpi=90,bbox_inches='tight')
def zh(m,x,y,z0=-10): return [round(z0+h,2) for h in hits(m,[x,y,z0],[0,0,1])]
for x in np.arange(-11.5,-4.4,0.5): print('x',x,'y10.5 base',zh(B,x,10.5))
for x in np.arange(-36,-29.4,0.5): print('x',x,'y10.5 base',zh(B,x,10.5))
