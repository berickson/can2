from common import *
Y=L('Yoke'); T=L('TiltStrap'); S=L('TiltServo')
for x in [-17,-15.1,-13,-11.2,-9.5,-7.4,-5.5]:
  for z in [121.0,121.6,123.0,124.4,125.0]:
    print(f'x{x} z{z}: yoke',[round(h,2) for h in hits(Y,[x,0,z],[0,1,0]) if h<0][-4:],' strap',[round(h,2) for h in hits(T,[x,0,z],[0,1,0]) if h<0][-2:])
