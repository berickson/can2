from common import *
B=L('Base'); C=L('BearingCap')
def zh(m,x,y,z0=-10): return [round(z0+h,2) for h in hits(m,[x,y,z0],[0,0,1])]
for (x,y) in [(-33,16.85),(-33,-16.85),(26,13.5),(26,-13.5)]:
    print((x,y),'base',zh(B,x,y),' cap',zh(C,x,y))
    for dr in [1.4,1.9,2.5,2.9,3.1,3.5]:
        print('   dr',dr,'cap',zh(C,x+dr,y),'base',zh(B,x+dr,y)[-2:], 'base -dr', zh(B,x-dr,y)[-2:])
