import sys; sys.path.insert(0,'scripts')
from common import *
P=['Base','PanServo','BearingCap','PanHub','RaceClamp','Bearing']
section(P,[0,10.25,0],[0,1,0],'baseY10.png',xlim=(-40,33),ylim=(-6,70))
section(P,[-8.27,0,0],[1,0,0],'baseX-8.png',xlim=(-30,30),ylim=(-6,70))
for z in [-2,2,10,18,30,45]:
    section(P,[0,0,z],[0,0,1],f'baseZ{z}.png',xlim=(-40,33),ylim=(-30,30))
