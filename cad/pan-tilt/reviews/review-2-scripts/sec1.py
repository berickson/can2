import sys; sys.path.insert(0,'scripts')
from common import *
ALL=PRINTED+['Bearing','PanServo','TiltServo','OAKD','BusPlugs','USBplug']
section(ALL,[0,0,0],[0,1,0],'secY0.png',title='Y=0 (XZ)')
section(ALL,[0,0,0],[1,0,0],'secX0.png',title='X=0 (YZ)')
for y in [-22,-17,17,22,25]:
    section(ALL,[0,y,0],[0,1,0],f'secY{y}.png',title=f'Y={y}',ylim=(40,190))
