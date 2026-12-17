import sys; sys.path.insert(0,'scripts')
from common import *
P=['PanHead','TiltStrap','TiltServo','PanHub','RaceClamp','BearingCap','Bearing','Base','PanServo']
for z in [55,57,60,63,65.5,68,70,74,78,85,92,98]:
    section(P,[0,0,z],[0,0,1],f'secZ{z}.png',title=f'Z={z}',xlim=(-52,35),ylim=(-52,30))
