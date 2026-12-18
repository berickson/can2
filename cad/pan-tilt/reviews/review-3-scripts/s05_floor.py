from common import *
B=L('Base')
for z0,z1 in [(0.05,5),(5,10),(10,15),(15,20),(20,51)]:
    box=trimesh.creation.box(bounds=[[-35.15,-12.35,z0],[10.15,12.35,z1]])
    print(z0,z1,'base material inside servo footprint:',round(inter_vol(B,box),3))
# servo bottom features
S=L('PanServo')
s=S.section(plane_origin=[0,0,16.0],plane_normal=[0,0,1]); print('servo z16 section bounds',s.bounds if s else None)
s=S.section(plane_origin=[0,0,15.2],plane_normal=[0,0,1]); print('servo z15.2 section bounds',s.bounds if s else None)
# base wall top heights / cradle
for x,y in [(-37,0),(11.5,0),(-12,-14),(-12,14),(-30,13.9),(-20,-13.9)]:
    print((x,y),'base z hits',hits(B,[x,y,0],[0,0,1]))
