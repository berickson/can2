import numpy as np, arm, check_helpers as h
M = arm.mount_T(192.0, -250, 140, 180)
def moving(p): p=dict(p); p.pop("base_link",None); return p
best=[]
for pan in range(-110,111,10):
  for sl in range(-100,101,10):
    for el in range(-97,98,10):
      for wf in (-90,-60,-30,0,30,60,90):
        q=np.radians([pan,sl,el,wf,-87.2])
        F=arm.link_frames(q)["gripper_frame_link"]
        if abs(F[2,2])>0.5: continue
        pts=moving(arm.arm_points(M,q,0.0)); cp,c,ax=h.held_can_pts(q); pts["held_can"]=cp
        A=np.vstack(list(pts.values()))
        if A[:,0].max()>225 or A[:,1].min()<-348 or A[:,1].max()>100 or A[:,2].max()>460: continue
        if np.degrees(np.arccos(ax[2]))>30: continue
        w=min(v[0] for v in arm.clearances(pts,arm.FRAME).values())
        if w<10: continue
        best.append((round(A[:,2].max()), round(A[:,0].min()), round(w,1), [pan,sl,el,wf], c.round(0).tolist()))
best.sort()
print(len(best))
for b in best[:6]: print(b)
