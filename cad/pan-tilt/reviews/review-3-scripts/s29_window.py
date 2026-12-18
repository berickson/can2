from common import *
Yk=L('Yoke')
ys=np.arange(-25,25.1,1.0); zs=np.arange(135.5,148.5,1.0)
O=np.array([[13.0,y,z] for z in zs for y in ys]); D=np.tile([-1,0,0],(len(O),1))
loc,ir,it=Yk.ray.intersects_location(O,D,multiple_hits=False)
hx=np.full(len(O),np.nan); hx[ir]=loc[:,0]
g=hx.reshape(len(zs),len(ys))
print('first yoke hit X going -X from front band underside (nan = clear to bed); rows z, cols y -25..25')
for i,z in enumerate(zs): print(f'z{z:6.1f} '+''.join('.' if np.isnan(v) else ('#' if v>-18 else 'b') for v in g[i]))
# back plate openings map at X=-20.5
ys2=np.arange(-28,28.1,0.5); zs2=np.arange(130,184,0.5)
O=np.array([[-15,y,z] for z in zs2 for y in ys2]); D=np.tile([-1,0,0],(len(O),1))
loc,ir,it=Yk.ray.intersects_location(O,D,multiple_hits=False)
hx=np.full(len(O),np.nan); hx[ir]=loc[:,0]; g=hx.reshape(len(zs2),len(ys2))
op=np.isnan(g)
for i in range(0,len(zs2),2):
    print(f'z{zs2[i]:6.1f} '+''.join('.' if op[i,j] else '#' for j in range(0,len(ys2),2)))
