from common import *
P=L('PanHead'); S=L('TiltServo'); T=L('TiltStrap')
print('head pilot along X at y7 z81.5 (strap screw):',[round(30-h,2) for h in hits(P,[30,7,81.5],[-1,0,0])])
for dz in [0.6,0.7,0.8,0.9,1.0]:
    print(' z+%.1f'%dz,[round(30-h,2) for h in hits(P,[30,7,81.5+dz],[-1,0,0])][:2], ' z-%.1f'%dz,[round(30-h,2) for h in hits(P,[30,7,81.5-dz],[-1,0,0])][:2])
print('strap slot at y7: z-line hits through flange x=20.5',[round(70+h,2) for h in hits(T,[20.5,7,70],[0,0,1])])
print('strap slot at z81.8: y-line hits x=20.5',[round(h,2) for h in hits(T,[20.5,0,81.8],[0,1,0])])
# tilt holder side screws along Y
for x in [10.3,-10.3]:
  for z in [78.2,74.4]:
    print(f'Y-line x{x} z{z}: head',[round(h,2) for h in hits(P,[x,0,z],[0,1,0])],' servo',[round(h,2) for h in hits(S,[x,0,z],[0,1,0])])
for x in [10.3]:
  for z in [78.2]:
    for dx in [0.8,1.0,1.1,1.5,2.0,2.5,3.0]:
        print(' +Y screw dx',dx,'head',[round(h,2) for h in hits(P,[x+dx,0,z],[0,1,0])])
  for z in [74.4]:
    for dx in [0.8,1.0,1.1,1.5,2.0,2.5,3.0]:
        print(' -Y screw dx',dx,'head',[round(h,2) for h in hits(P,[x+dx,0,z],[0,1,0])])
