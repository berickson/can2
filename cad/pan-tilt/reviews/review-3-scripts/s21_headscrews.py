from common import *
P=L('PanHead'); H=L('PanHub')
def zh(m,x,y,z0=60): return [round(z0+h,2) for h in hits(m,[x,y,z0],[0,0,1])]
for (cx,cy) in [(11.85,0),(-11.85,0),(0,11.85),(0,-11.85)]:
    print('screw at',(cx,cy))
    for dr in [0,0.9,1.1,1.5,1.9,2.1,2.3,2.6]:
        for ang in [0,90,180,270]:
            a=np.radians(ang); x=cx+dr*np.cos(a); y=cy+dr*np.sin(a)
            print(f'   dr{dr} ang{ang} ({x:.2f},{y:.2f}) head {zh(P,x,y)}')
