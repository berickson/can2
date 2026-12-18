from common import *
P=L('PanHead'); S=L('TiltServo')
for x in [7.0,8.5,9.0,10.3,11.6,12.0]:
  for z in [74.4,78.2]:
    print(f'x{x} z{z}: head',[round(h,2) for h in hits(P,[x,0,z],[0,1,0])],' servo',[round(h,2) for h in hits(S,[x,0,z],[0,1,0])])
for z in [73,74.4,76,77,78.2,80]:
    print('z',z,'servo y at x 10.3+-1.3:',[round(h,2) for h in hits(S,[11.6,0,z],[0,1,0])],[round(h,2) for h in hits(S,[9.0,0,z],[0,1,0])])
