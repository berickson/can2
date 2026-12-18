from common import *
for ang in [0,45,90,225]:
    a=np.radians(ang); n=[-np.sin(a),np.cos(a),0]
    # plane containing Z axis and direction ang: normal perpendicular
    names=['Base','BearingCap','PanHub','Bearing','PanServo','PanHead']
    fig,ax=plt.subplots(figsize=(12,8))
    for nm in names:
        s=L(nm).section(plane_origin=[0,0,0],plane_normal=n)
        if s is None: continue
        for e in s.discrete:
            r=e[:,0]*np.cos(a)+e[:,1]*np.sin(a)
            ax.plot(r,e[:,2],'-',color=COL[nm],lw=0.8)
        ax.plot([],[],color=COL[nm],label=nm)
    ax.set_xlim(-30,30); ax.set_ylim(45,75); ax.set_aspect('equal'); ax.legend(fontsize=7); ax.minorticks_on(); ax.grid(True,which='major',lw=0.4); ax.grid(True,which='minor',lw=0.15)
    ax.set_title(f'radial section at {ang} deg (r along that direction)')
    fig.savefig(OUT+f'pan_rad_{ang}.png',dpi=100,bbox_inches='tight'); plt.close(fig)
fig,axs=plt.subplots(2,3,figsize=(21,14))
for ax,z in zip(axs.flat,[53,55,57.5,62,66.5,67.6]):
    for nm in ['BearingCap','PanHub','Bearing','PanHead','PanServo','Base']:
        for e in sec2d(L(nm),[0,0,z],[0,0,1]): ax.plot(e[:,0],e[:,1],'-',color=COL[nm],lw=0.7)
    ax.set_aspect('equal'); ax.set_title(f'z={z}'); ax.set_xlim(-30,30); ax.set_ylim(-30,30); ax.grid(True)
fig.savefig(OUT+'pan_z_sections.png',dpi=80,bbox_inches='tight')
