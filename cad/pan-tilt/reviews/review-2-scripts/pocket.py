import sys; sys.path.insert(0,'scripts')
from common import *
def span(n,o,d):
    h=hits(n,o,d); return h
for z in [74,80,86]:
  for x in [0,5,-5,10.3]:
    print('z',z,'x',x,'PanHead Y',span('PanHead',[x,0,z],[0,1,0]),' servo Y',span('TiltServo',[x,0,z],[0,1,0]))
  for y in [0,8,-8,14]:
    print('z',z,'y',y,'PanHead X',span('PanHead',[0,y,z],[1,0,0]),' servo X',span('TiltServo',[0,y,z],[1,0,0]))
print('PanHead floor at (0,8)',hits('PanHead',[0,8,0],[0,0,1]),'servo',hits('TiltServo',[0,8,0],[0,0,1]))
print('Base pocket')
for z in [25,40,50]:
    print(z,'X',hits('Base',[-10,0,z],[1,0,0]),'servo',hits('PanServo',[-10,0,z],[1,0,0]))
    print(z,'Y',hits('Base',[-10,0,z],[0,1,0]),'servo',hits('PanServo',[-10,0,z],[0,1,0]))
