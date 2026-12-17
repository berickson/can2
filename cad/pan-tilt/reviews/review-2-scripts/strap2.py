import sys; sys.path.insert(0,'scripts')
from common import *
for z in [78,82,86,87.8]:
    print(z,'strap X',hits('TiltStrap',[0,0,z],[1,0,0]),'panhead X',hits('PanHead',[0,0,z],[1,0,0]))
print('strap rib z', [hits('TiltStrap',[x,0,0],[0,0,1])[:1] for x in [-6,-3,0,3,6]])
print('servo top z', [hits('TiltServo',[x,y,0],[0,0,1])[-1:] for x,y in [(-6,0),(0,0),(6,0),(0,9),(0,-9)]])
