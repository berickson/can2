import sys; sys.path.insert(0,'scripts')
from common import *
for dx in [0.9,1.2,1.6,2.0,2.4,3.0,4.0]:
    print('dx',dx,'base',hits('Base',[-8.27+dx,10.25,0],[0,0,1]),'servo',hits('PanServo',[-8.27+dx,10.25,0],[0,0,1]))
