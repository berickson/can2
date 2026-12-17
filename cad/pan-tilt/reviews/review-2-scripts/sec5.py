import sys; sys.path.insert(0,'scripts')
from common import *
P=['PanHead','TiltStrap','TiltServo','PanHub','BusPlugs','Yoke']
for x in [-10.3,10.3,15.5,-15.5]:
    section(P,[x,0,0],[1,0,0],f'phX{x}.png',title=f'X={x}',xlim=(-52,30),ylim=(64,128))
for y in [20,-20.5,0]:
    section(P,[0,y,0],[0,1,0],f'phY{y}.png',title=f'Y={y}',xlim=(-26,26),ylim=(64,128))
section(['PanHead'],[0,0,68],[0,0,1],'phZ68.png',xlim=(-52,30),ylim=(-52,30))
section(['PanHead'],[0,0,70.5],[0,0,1],'phZ70.5.png',xlim=(-52,30),ylim=(-52,30))
