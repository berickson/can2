import sys; sys.path.insert(0,'scripts')
from common import *
mov=['Yoke','OAKD','USBplug']
sta=['PanHead','TiltStrap','TiltServo','BusPlugs']
M={n:to_mf(L(n)) for n in mov+sta}
def T(m,deg):
    R=rot_tilt(deg)[:3,:4]
    return m.transform(R.T.tolist() if False else np.asarray(R,dtype=np.float32))
res={}
for deg in list(np.arange(-50,0,1.0))+list(np.arange(0,100.5,1.0)):
    row=[]
    for a in mov:
        ma=M[a].transform(np.asarray(rot_tilt(deg)[:3,:4],np.float32))
        for b in sta:
            v=(ma^M[b]).volume()
            if v>1e-3: row.append(f'{a}x{b}={v:.2f}')
    print(f'rotY {deg:+6.1f} (tilt {-deg:+6.1f}):', ' '.join(row))
