import sys; sys.path.insert(0,'scripts')
from common import *
P=['PanHead','TiltServo']
for y in [-17.0,-15.5,-13,13,15.0,16.0,17.0]:
    section(P,[0,y,0],[0,1,0],f'tsY{y}.png',title=f'Y={y}',xlim=(-20,20),ylim=(66,120))
