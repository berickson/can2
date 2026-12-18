from common import *
B=L('Base'); C=L('BearingCap'); H=L('PanHub'); Bg=L('Bearing')
def zh(m,x,y,z0=-10): return [round(z0+h,2) for h in hits(m,[x,y,z0],[0,0,1])]
for (x,y) in [(-30,13.9),(-20,-13.9),(30,-13.9),(20,13.9),(-30,-13.9),(-20,13.9)]:
    print((x,y),'base',zh(B,x,y),' cap',zh(C,x,y))
    for dr in [0.9,1.1,1.2,1.25,1.3,1.4]:
        print('   dr',dr,'base',zh(B,x+dr,y)[-2:],' cap',zh(C,x+dr,y)[:2])
# cap screw holes: find vertical holes in cap flange
xs=np.arange(-37.5,31,0.25); ys=np.arange(-27,27,0.25)
O=np.array([[x,y,70] for x in xs for y in ys])
loc,ir,it=C.ray.intersects_location(O,np.tile([0,0,-1],(len(O),1)),multiple_hits=False)
z=np.full(len(O),np.nan); z[ir]=loc[:,2]; z=z.reshape(len(xs),len(ys))
from scipy import ndimage
r=np.hypot(*np.meshgrid(xs,ys,indexing='ij'))
mask=np.isnan(z)&(r>27.5)
inside_bbox=ndimage.binary_fill_holes(~np.isnan(z))
lab,n=ndimage.label(mask&inside_bbox)
for i in range(1,n+1):
    a,b=np.where(lab==i); print('cap through-hole centre (%.2f,%.2f) dia ~%.2f'%(xs[a].mean(),ys[b].mean(),2*np.sqrt(len(a)*0.0625/np.pi)))
