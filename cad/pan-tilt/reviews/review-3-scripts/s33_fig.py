from common import *
T=rot_tilt(-92)
section(['Yoke','TiltServo','TiltStrap','BusPlugs'],[4.0,0,0],[1,0,0],'fig_lips_tilt_m92.png',xlim=(-26,26),ylim=(88,112),title='X=4 section at tilt -92 (nose down): driven lip 0.2 mm off the case +Y face, idler lip 0.6 mm over the bus plugs',transforms={'Yoke':T})
