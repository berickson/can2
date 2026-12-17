import sys; sys.path.insert(0,'scripts')
from common import *
mov=['Yoke','OAKD','OAKDmesh','USBplug']
sta=['PanHead','TiltStrap','TiltServo','BusPlugs']
# restrict static samples to region near yoke envelope: radius from tilt axis <= 90
S={}
for b in sta:
    p=samples(L(b),0.3); S[b]=(cKDTree(p),p)
P={a:samples(L(a),0.3) for a in mov}
worst={}
for deg in np.arange(-46.5,92.31,1.5).tolist()+[-46.8,92.3]:
    R=rot_tilt(deg)
    for a in mov:
        pa=trimesh.transformations.transform_points(P[a],R)
        for b in sta:
            d,i=S[b][0].query(pa,distance_upper_bound=6)
            k=np.argmin(d)
            if d[k]<6:
                key=(a,b)
                if key not in worst or d[k]<worst[key][0]: worst[key]=(d[k],-deg,pa[k].round(1).tolist())
for k,v in sorted(worst.items(),key=lambda x:x[1][0]):
    print(k, 'min %.2f mm at tilt %+.1f near %s'%v)
