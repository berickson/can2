import sys; sys.path.insert(0,'scripts')
from common import *
names=['motor_holder_so101_base_v1','motor_holder_so101_wrist_v1','base_motor_holder_so101_v1','wrist_roll_pitch_so101_v2','rotation_pitch_so101_v1','upper_arm_so101_v1','sts3215_03a_v1','base_so101_v2']
for n in names:
    m=trimesh.load(SO+n+'.stl'); m.apply_scale(1000)
    m.export(OUT+'../so_'+n+'.stl')
    print(n, 'wt',m.is_watertight,'vol %.1f cm3'%(m.volume/1000), 'ext',np.round(m.extents,2), 'bounds',np.round(m.bounds,1).tolist())
