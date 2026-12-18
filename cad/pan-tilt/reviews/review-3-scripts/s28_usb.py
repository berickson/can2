from common import *
section(['Yoke','USBplug','OAKDmesh','TiltStrap'],[5,0,0],[1,0,0],'usb_secX5.png',xlim=(-40,20),ylim=(115,145))
section(['Yoke','USBplug','OAKDmesh'],[0,-8.5,0],[0,1,0],'usb_secYm8.png',xlim=(-25,20),ylim=(120,145))
U=L('USBplug'); Yk=L('Yoke')
for y in [10,6,2,-2,-8.5,-15,-20,-25,-30]:
    print('y',y,'usb z-extent at x5', [round(100+h,2) for h in hits(U,[5,y,100],[0,0,1])],' yoke',[round(100+h,2) for h in hits(Yk,[5,y,100],[0,0,1])][:4])
