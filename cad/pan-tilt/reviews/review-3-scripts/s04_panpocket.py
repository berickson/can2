from common import *
B=L('Base'); S=L('PanServo')
# what's under the servo: z-hits of Base on grid across servo footprint
xs=np.arange(-35,10.5,1.0); ys=np.arange(-12,12.5,1.0)
top=np.full((len(ys),len(xs)),np.nan)
O=[];Dd=[]
for j,y in enumerate(ys):
    for i,x in enumerate(xs):
        O.append([x,y,14.0]); Dd.append([0,0,-1])
loc,ir,it=B.ray.intersects_location(np.array(O),np.array(Dd),multiple_hits=False)
z=np.full(len(O),np.nan); z[ir]=loc[:,2]
z=z.reshape(len(ys),len(xs))
np.set_printoptions(linewidth=250,precision=0,suppress=True)
print('Base top surface below z14 under servo footprint (rows y -12..12, cols x -35..10):')
print(z)
# servo bottom
loc,ir,it=S.ray.intersects_location(np.array(O)*[1,1,0]+[0,0,-10],np.tile([0,0,1],(len(O),1)),multiple_hits=False)
zs=np.full(len(O),np.nan); zs[ir]=loc[:,2]; print('servo bottom z min', np.nanmin(zs), 'max', np.nanmax(zs))
# Base sections at several Z to measure pocket
for zz in [5,10,17,20,25,30,40,45,50,52,53]:
    s=B.section(plane_origin=[0,0,zz],plane_normal=[0,0,1])
    ss=S.section(plane_origin=[0,0,zz],plane_normal=[0,0,1])
    # find pocket inner faces along y=0 and x=-12.5 lines
    def inner(m,o,d):
        h=hits(m,o,d); return h
    hx=hits(B,[-12.5,0,zz],[1,0,0]); hy=hits(B,[-12.5,0,zz],[0,1,0])
    sx=hits(S,[-12.5,0,zz],[1,0,0]); sy=hits(S,[-12.5,0,zz],[0,1,0])
    print(f'z{zz}: base along X {hx}  servo {sx}\n      base along Y {hy}  servo {sy}')
import sys
np.set_printoptions(threshold=100000,linewidth=300)
print('cols x:',xs)
for j,y in enumerate(ys): print(f'y{y:5.0f} '+' '.join('  .' if np.isnan(v) else f'{v:3.0f}' for v in z[j]))
