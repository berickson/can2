import numpy as np, arm
M = arm.mount_T(192.0, -250, 140, 180)
def moving(p): p=dict(p); p.pop("base_link",None); return p
best=[]
for pan in range(-110,111,5):
  for sl in range(-100,101,10):
    for el in range(-97,98,10):
      for wf in (-90,-60,-30,0,30,60,90):
        q=np.radians([pan,sl,el,wf,-87.2])
        pts=moving(arm.arm_points(M,q,0.0)); A=np.vstack(list(pts.values()))
        # stay over the left rail strip: x 120..225, behind the front wheel front, low
        if A[:,0].max()>225 or A[:,0].min()<100 or A[:,1].min()<-348 or A[:,1].max()>100 or A[:,2].max()>460: continue
        w=min(v[0] for v in arm.clearances(pts,arm.FRAME).values())
        if w<8: continue
        best.append((A[:,2].max(), A[:,1].max()-A[:,1].min(), w, [pan,sl,el,wf], A.min(0).round(0).tolist(), A.max(0).round(0).tolist()))
best.sort()
for b in best[:8]: print(b)
