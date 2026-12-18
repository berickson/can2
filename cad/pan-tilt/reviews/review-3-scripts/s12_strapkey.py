from common import *
P=L('PanHead'); T=L('TiltStrap')
# key: scan along Y at X=15.6 (middle of +X wall) for head top and strap bottom
for x in [13,14,15.6,17,18.5]:
  for y in [-12,-8,-4,0,2,3.8,4.2,6,8,9.8,10.2,12,14]:
    h=[round(80+v,2) for v in hits(P,[x,y,80],[0,0,1])]; s=[round(80+v,2) for v in hits(T,[x,y,80],[0,0,1])]
    print(f'x{x} y{y:5.1f} head {h}  strap {s}')
  print()
for x in [-15.6]:
  for y in [-8,0,6,8]:
    print('x',x,y,'head',[round(80+v,2) for v in hits(P,[x,y,80],[0,0,1])],'strap',[round(80+v,2) for v in hits(T,[x,y,80],[0,0,1])])
