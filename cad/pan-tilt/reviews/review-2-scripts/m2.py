import sys; sys.path.insert(0,'scripts')
from common import *
print('PanHead cbore around (5,5):')
for dr in [1.4,2.0,2.6,2.9,3.1]:
    print('  r',dr, hits('PanHead',[5+dr/1.414,5+dr/1.414,0],[0,0,1]))
print('Hub radius at z 54..58, angle 0 and 110 (clamp holes)')
for z in [53.6,54.5,55.5,56.5,57.5,58.5]:
    for a in [0,110,240,45]:
        t=np.radians(a); h=[x for x in hits('PanHub',[0,0,z],[np.cos(t),np.sin(t),0]) if x>0]
        print('  z',z,'ang',a,'hub r hits',h)
print('clamp bore r at z 58')
for a in [0,30,110]:
    t=np.radians(a); print(a,[x for x in hits('RaceClamp',[0,0,58],[np.cos(t),np.sin(t),0]) if x>0])
print('pan servo holes bottom:')
for p in [(-8.27,10.25),(-32.79,10.25)]:
    print(p, 'servo',hits('PanServo',[p[0],p[1],0],[0,0,1]),'base',hits('Base',[p[0],p[1],0],[0,0,1]))
    print(' off1', 'servo',hits('PanServo',[p[0]+1.0,p[1],0],[0,0,1]))
