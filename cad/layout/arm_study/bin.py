import numpy as np, arm, sys


M = arm.mount_T(192.0, -250, 140, 180); Minv=np.linalg.inv(M)
from check_helpers import held_can_pts
def moving(p): p=dict(p); p.pop("base_link",None); return p
for H in (250, 300):
  for D in (200, 250, 300):
    R=D/2; best=None
    for bxc in range(-100, 101, 25):
        byc = -348 - 15 - R
        binob = arm.CylZ("bin", bxc, byc, R, 0, H)
        for ang in np.radians(range(0, 360, 30)):
            for rr in (0, 25, 50, 75):
                cx, cy = bxc + rr*np.cos(ang), byc + rr*np.sin(ang)
                for zc in (H+75, H+100, H+130):
                    pos = (Minv[:3,:3]@np.array([cx,cy,zc])+Minv[:3,3])/1000
                    rad=np.array([pos[0]-0.0388,pos[1],0]); rad/=np.linalg.norm(rad)
                    q = arm.KIN.ik(pos, rad)
                    if q is None: continue
                    pts=moving(arm.arm_points(M,q,0.0)); cp,c,ax=held_can_pts(q)
                    pts["held_can"]=cp
                    if cp[:,2].min() < H+10: continue
                    if np.hypot(c[0]-bxc, c[1]-byc) > R-45: continue
                    w=min(v[0] for v in arm.clearances(pts, arm.FRAME+[binob]).values())
                    if w>=10 and (best is None or w>best[0]): best=(round(w,1),(bxc,round(byc)),tuple(c.round(0).tolist()),np.degrees(q).round(0).tolist())
    print("bin H",H,"D",D,"->",best, flush=True)
