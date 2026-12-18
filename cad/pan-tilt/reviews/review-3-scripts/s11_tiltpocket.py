from common import *
P=L('PanHead'); S=L('TiltServo'); T=L('TiltStrap')
for z in [73,76,80,85,87.5]:
    for o,d,lab in [([0,0,z],[1,0,0],'X at y0'),([0,0,z],[0,1,0],'Y at x0'),([0,10,z],[1,0,0],'X at y10'),([8,0,z],[0,1,0],'Y at x8')]:
        print(f'z{z} {lab}: head {[round(h,2) for h in hits(P,o,d)]}  servo {[round(h,2) for h in hits(S,o,d)]}')
print('pocket floor / servo bottom')
for x,y in [(0,0),(8,8),(-8,-12),(10,15)]:
    print((x,y),'head',[round(60+h,2) for h in hits(P,[x,y,60],[0,0,1])],'servo',[round(60+h,2) for h in hits(S,[x,y,60],[0,0,1])][:3])
print('strap')
for z in [90,95,100,105,110,115]:
    for o,d,lab in [([0,0,z],[1,0,0],'X at y0'),([0,0,z],[0,1,0],'Y at x0')]:
        print(f'z{z} {lab}: strap {[round(h,2) for h in hits(T,o,d)]}  servo {[round(h,2) for h in hits(S,o,d)]}')
for x,y in [(0,0),(-6,0),(-3,0),(6,5),(0,8)]:
    print((x,y),'strap',[round(100+h,2) for h in hits(T,[x,y,100],[0,0,1])],'servo',[round(100+h,2) for h in hits(S,[x,y,100],[0,0,1])])
