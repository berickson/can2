import sys; sys.path.insert(0,'scripts')
from common import *
for x,z in [(10.3,78.2),(-10.3,78.2),(10.3,74.4),(10.3,99.0)]:
    for dz in [0,0.5,0.7,0.9]:
        print('servo line Y at x=%.1f z=%.1f'%(x,z+dz), hits('TiltServo',[x,0,z+dz],[0,1,0]))
    print('   panhead', hits('PanHead',[x,0,z],[0,1,0]), ' panhead at r=1.5', hits('PanHead',[x,0,z+1.5],[0,1,0]),' r=1.9',hits('PanHead',[x,0,z+1.9],[0,1,0]))
