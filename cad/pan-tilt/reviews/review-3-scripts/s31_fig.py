from common import *
section(['PanHead','PanHub','TiltServo'],[0,0,0],[0,1,0],'fig_head_screw_blocked.png',xlim=(5,20),ylim=(62,80),title='Y=0 section: M2 head screw at X 11.85 under the pocket wall/fillet')
section(['Yoke','TiltServo','TiltStrap'],[0,18,0],[0,1,0],'fig_driven_lip_case.png',xlim=(-15,15),ylim=(92,122),title='Y=18 plane (rest): driven lip vs case +Y face',transforms=None)
T=rot_tilt(-80)
section(['Yoke','TiltServo'],[0,17.1,0],[0,1,0],'fig_driven_lip_case_m80.png',xlim=(-15,15),ylim=(92,122),title='Y=17.1 plane, yoke at tilt -80: lip end over the case face',transforms={'Yoke':T})
