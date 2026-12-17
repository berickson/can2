import sys; sys.path.insert(0,'scripts')
from common import *
P=['PanHead','PanHub','RaceClamp','BearingCap','Bearing','Base','PanServo','TiltServo']
section(P,[0,0,0],[1,0,0],'zoomX0_pan.png',xlim=(-30,30),ylim=(45,75),title='X=0 pan stack')
section(P,[0,0,0],[0,1,0],'zoomY0_pan.png',xlim=(-40,32),ylim=(45,75),title='Y=0 pan stack')
# plane through lug at 60 deg and tooth at 240
n=[-np.sin(np.radians(60)),np.cos(np.radians(60)),0]
s=L('RaceClamp')
for nm in ['RaceClamp','BearingCap','PanHub','Bearing']:
    pass
