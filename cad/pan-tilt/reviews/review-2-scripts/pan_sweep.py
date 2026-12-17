import sys; sys.path.insert(0,'scripts')
from common import *
mov=['RaceClamp','PanHub','PanHead','TiltStrap','TiltServo','Yoke','OAKD','BusPlugs','USBplug']
sta=['BearingCap','Base','PanServo']
M={n:to_mf(L(n)) for n in mov+sta}
first={}
angs=np.arange(0,181,2.0).tolist()+np.arange(150,170,0.25).tolist()
for sgn in (1,-1):
  for a in sorted(set(angs)):
    deg=sgn*a; R=np.asarray(rot_pan(deg)[:3,:4],np.float32)
    row=[]
    for m in mov:
        mm=M[m].transform(R)
        for s in sta:
            v=(mm^M[s]).volume()
            if v>1e-3: row.append(f'{m}x{s}={v:.2f}')
    if row:
        print(f'pan {deg:+.2f}:',' '.join(row)); break
