import sys; sys.path.insert(0,'scripts')
from common import *
for x in [0,1.5,2.5,3.2,3.6,4,5,6,8,9.5,10.5,12]:
    print('x=%5.1f'%x,'servo Y',hits('TiltServo',[x,0,107.2],[0,1,0]),'\n        yoke Y',hits('Yoke',[x,0,107.2],[0,1,0]))
# hole centres: along X through bolt hole row at z=107.2+5
for z in [107.2+5, 107.2-5,107.2]:
  for y in [21.7,23.7,-19.7,-22]:
    print('z',z,'y',y,'yoke X',hits('Yoke',[0,y,z],[1,0,0]))
