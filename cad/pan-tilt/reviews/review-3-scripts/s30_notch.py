from common import *
H=L('PanHub'); P=L('PanHead')
def zh(m,x,y,z0=60): return [round(z0+h,2) for h in hits(m,[x,y,z0],[0,0,1])]
r=11.85
for a in np.arange(212,238.1,1.0):
    t=np.radians(a); x,y=r*np.cos(t),r*np.sin(t)
    print(f'ang {a:5.1f} hub {zh(H,x,y)[-2:]}  head {zh(P,x,y)[:2]}')
