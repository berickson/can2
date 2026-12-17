import sys; sys.path.insert(0,'scripts')
from common import *
# profile lug & tooth in a radial plane: polar sampling with rays
def radial_profile(n, ang, zs, rmax=26):
    a=np.radians(ang); d=[np.cos(a),np.sin(a),0]
    out=[]
    for z in zs:
        h=[t for t in hits(n,[0,0,z],d) if t>0]
        out.append((z,h))
    return out
zs=np.arange(52.2,66,0.5)
for ang in [50,60,70]:
    print('RaceClamp ang',ang)
    for z,h in radial_profile('RaceClamp',ang,zs):
        if h: print('  z %.1f r'%z,np.round(h,2))
for ang in [-110,-120,-130]:
    print('BearingCap ang',ang)
    for z,h in radial_profile('BearingCap',ang,zs):
        if h: print('  z %.1f r'%z,np.round(h,2))
# angular extent of lug and tooth at mid height
for n,z,r in [('RaceClamp',55,17),('BearingCap',55,17),('BearingCap',57.5,18), ('BearingCap',54,16)]:
    th=np.radians(np.arange(-180,180,0.1)); pts=np.c_[r*np.cos(th),r*np.sin(th),np.full_like(th,z)]
    inside=L(n).contains(pts)
    idx=np.where(np.diff(inside.astype(int))!=0)[0]
    print(n,'z',z,'r',r,'transitions at deg',np.round(np.degrees(th[idx]),1))
