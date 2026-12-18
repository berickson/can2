from common import *
Hm=to_mf(L('PanHub')); Cm=to_mf(L('BearingCap')); Bm=to_mf(L('Base')); Pm=to_mf(L('PanHead'))
def rotm(m,deg):
    T=rot_pan(deg); return m.transform(T[:3,:].T.tolist() if False else np.asarray(T[:3,:]).T)
# manifold3d transform takes 3x4 (column-major?) -> use mesh-level transform instead for safety
hub=L('PanHub'); head=L('PanHead')
def vol(a,b): return (to_mf(a)^b).volume()
first={}
for sgn in [1,-1]:
    for d in np.arange(150,172,0.5):
        h=hub.copy(); h.apply_transform(rot_pan(sgn*d))
        v=vol(h,Cm)
        if v>0.01:
            print('hub hits cap at pan',sgn*d,'vol',round(v,3)); first[sgn]=d; break
for d in range(-160,161,20):
    h=hub.copy(); h.apply_transform(rot_pan(d)); hd=head.copy(); hd.apply_transform(rot_pan(d))
    print(d,'hub^cap',round(vol(h,Cm),3),'hub^base',round(vol(h,Bm),3),'head^cap',round(vol(hd,Cm),3),'head^base',round(vol(hd,Bm),3))
# contact face check at the stop: get intersection region at first+0.5
h=hub.copy(); h.apply_transform(rot_pan(first[1]+0.5)); im=inter_mesh(h,L('BearingCap'))
print('contact region bbox at +stop', np.round(im.bounds,2), 'r range', np.round([np.hypot(*im.vertices[:,:2].T).min(),np.hypot(*im.vertices[:,:2].T).max()],2))
