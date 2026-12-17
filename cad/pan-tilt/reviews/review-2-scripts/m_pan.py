import sys; sys.path.insert(0,'scripts')
from common import *
P=['PanHead','PanHub','RaceClamp','BearingCap','Bearing','PanServo','Base','TiltServo']
print('screw axis r=7.07 at (5,5)'); zline(P,5,5)
print('screw hole wall (5,6.4)'); zline(P,5,6.4)
print('horn r=4'); zline(P,4,0)
print('r=8 x'); zline(P,8,0)
print('r=13 x'); zline(P,13,0); print('r=15.4'); zline(P,15.4,0); print('r=16.0'); zline(P,0,-16.0); print('r=17'); zline(P,0,-17)
print('r=20.3'); zline(P,0,-20.3)
print('clamp hole (12.4,0)'); zline(P,12.4,0)
