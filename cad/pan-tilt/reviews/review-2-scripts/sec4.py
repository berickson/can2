import sys; sys.path.insert(0,'scripts')
from common import *
P=['Yoke','OAKDmesh','TiltServo','TiltStrap','PanHead','USBplug','BusPlugs']
for z in [100,107.2,115,125,133.5,140,150,160]:
    section(P,[0,0,z],[0,0,1],f'yZ{z}.png',title=f'Z={z}',xlim=(-35,35),ylim=(-60,60))
for x in [-19.5,-10,5,12,14.5]:
    section(P,[x,0,0],[1,0,0],f'yX{x}.png',title=f'X={x}',xlim=(-60,60),ylim=(65,190))
