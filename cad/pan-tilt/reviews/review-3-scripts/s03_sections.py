from common import *
section(['PanHead','TiltStrap','TiltServo','Yoke','BusPlugs','USBplug','OAKD'],[0,0,0],[1,0,0],'secX0.png',xlim=(-32,32),ylim=(65,140))
section(['PanHead','TiltStrap','TiltServo','Yoke','BusPlugs','USBplug'],[0,0,0],[0,1,0],'secY0.png',xlim=(-30,30),ylim=(65,140))
section(['PanHead','TiltStrap','TiltServo','Yoke'],[0,20,0],[0,1,0],'secY20.png',xlim=(-25,25),ylim=(85,130))
section(['PanHead','TiltStrap','TiltServo','Yoke','BusPlugs'],[0,-20,0],[0,1,0],'secYm20.png',xlim=(-25,25),ylim=(85,140))
section(['Base','BearingCap','PanHub','Bearing','PanServo','PanHead'],[0,0,0],[0,1,0],'pan_secY0.png',xlim=(-40,35),ylim=(-5,75))
section(['Base','BearingCap','PanHub','Bearing','PanServo','PanHead'],[0,0,0],[1,0,0],'pan_secX0.png',xlim=(-30,30),ylim=(-5,75))
