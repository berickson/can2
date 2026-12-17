import sys; sys.path.insert(0,'scripts')
from common import *
for r in [11.5,13,14,14.9,15.1,16.3,16.6]:
    print('r',r,'hub',hits('PanHub',[0,r,0],[0,0,1]),'clamp',hits('RaceClamp',[0,r,0],[0,0,1]),'bearing',hits('Bearing',[0,r,0],[0,0,1]))
for z in [59.5,62,65.5,66.5]:
    print('z',z,'hub r',[x for x in hits('PanHub',[0,0,z],[0,1,0]) if x>0],'bearing r',[x for x in hits('Bearing',[0,0,z],[0,1,0]) if x>0],'cap r',[x for x in hits('BearingCap',[0,0,z],[0,1,0]) if x>0], 'panhead r',[x for x in hits('PanHead',[0,0,67.3],[1,0,0]) if x>0])
# bearing model inner ring land
for r in np.arange(15,21.1,0.25):
    print('bearing r %.2f'%r, hits('Bearing',[r,0,0],[0,0,1]))
