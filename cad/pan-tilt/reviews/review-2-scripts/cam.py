import sys; sys.path.insert(0,'scripts')
from common import *
m=L('OAKDmesh'); print('OAKDmesh bounds',m.bounds.round(2), 'wt',m.is_watertight, 'faces',len(m.faces))
y=L('Yoke')
for x,yy in [(0,0),(-5,0),(10,0),(0,15),(0,-15),(-12,10),(12,-20),(5,-6)]:
    print((x,yy),'yoke',hits('Yoke',[x,yy,0],[0,0,1]),' oakdmesh',hits('OAKDmesh',[x,yy,0],[0,0,1])[:4],' oakd',hits('OAKD',[x,yy,0],[0,0,1]))
