from common import *
Y=L('Yoke'); S=L('TiltServo'); T=L('TiltStrap')
for x,z in [(5,112.2),(-5,102.2),(0,107.2),(3.5,107.2),(4.0,107.2)]:
    print(f'Y-line x{x} z{z}: yoke',[round(h,2) for h in hits(Y,[x,0,z],[0,1,0])],' servo',[round(h,2) for h in hits(S,[x,0,z],[0,1,0])])
for dx in [1.5,1.7,2.0,2.5,2.9,3.1,3.3,3.6]:
    print(' cb probe dx',dx,'yoke',[round(h,2) for h in hits(Y,[5+dx,0,112.2],[0,1,0])])
# lips: radial profile at several angles about tilt axis on each side
for side,ys in [('driven',np.arange(17.0,21.01,0.2)),('idler',np.arange(-21.0,-15.99,0.2))]:
  for ang in [90,45,0,-30,-80,-100,180]:  # angle in XZ plane from +X toward +Z
    a=np.radians(ang)
    out=[]
    for r in np.arange(9.0,13.01,0.25):
        x=r*np.cos(a); z=TILT_Z+r*np.sin(a)
        h=hits(Y,[x,0,z],[0,1,0]); hs=hits(S,[x,0,z],[0,1,0])
        if side=='driven': hy=[v for v in h if v>0]; hsv=[v for v in hs if v>0]
        else: hy=[v for v in h if v<0]; hsv=[v for v in hs if v<0]
        out.append((r,hy[:2] if side=='driven' else hy[-2:],hsv[-2:] if side=='driven' else hsv[:2]))
    print(side,'ang',ang); [print('   r%.2f yoke %s servo %s'%(r,[round(v,2) for v in a1],[round(v,2) for v in b1])) for r,a1,b1 in out]
