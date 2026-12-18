from common import *
from scipy import ndimage
P=L('PanHead'); T=L('TiltStrap')
def scan(m,x0,dirx,ys,zs,lab):
    O=np.array([[x0,y,z] for y in ys for z in zs]); D=np.tile([dirx,0,0],(len(O),1))
    loc,ir,it=m.ray.intersects_location(O,D,multiple_hits=False)
    first=np.full(len(O),np.nan); first[ir]=loc[:,0]
    return first.reshape(len(ys),len(zs))
ys=np.arange(-16.5,16.51,0.1); zs=np.arange(75.5,96,0.1)
g=scan(T,30,-1,ys,zs,'')
# flange region is where most rays hit at 22.3; holes = rays that miss or hit deeper inside flange zone (y,z within flange bbox)
inflange=np.abs(g-22.3)<0.05
yy,zz=np.where(inflange); print('flange +X first-hit-at-22.3 region y',ys[yy.min()],ys[yy.max()],'z',zs[zz.min()],zs[zz.max()])
sub=~inflange
lab,n=ndimage.label(sub)
for i in range(1,n+1):
    a,b=np.where(lab==i)
    if a.min()==0 or a.max()==len(ys)-1 or b.min()==0 or b.max()==len(zs)-1: continue
    print('opening y %.1f..%.1f z %.1f..%.1f'%(ys[a.min()],ys[a.max()],zs[b.min()],zs[b.max()]),'hits',np.unique(np.round(g[lab==i],1))[:5])
g2=scan(P,30,-1,ys,np.arange(70,90,0.1),'')
zs2=np.arange(70,90,0.1)
wall=np.abs(g2-18.8)<0.05
lab,n=ndimage.label(~wall)
for i in range(1,n+1):
    a,b=np.where(lab==i)
    if a.min()==0 or a.max()==len(ys)-1 or b.min()==0 or b.max()==len(zs2)-1: continue
    print('head +X wall opening y %.1f..%.1f z %.1f..%.1f'%(ys[a.min()],ys[a.max()],zs2[b.min()],zs2[b.max()]),'hits',np.unique(np.round(g2[lab==i],1))[:6])
    yc=(ys[a.min()]+ys[a.max()])/2; zc=(zs2[b.min()]+zs2[b.max()])/2
    print('   x-line hits head at centre', [round(30-h,2) for h in hits(P,[30,yc,zc],[-1,0,0])])
