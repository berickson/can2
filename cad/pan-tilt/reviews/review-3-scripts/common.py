import trimesh, numpy as np, os
D='/private/tmp/claude-501/s/251297043154/scratchpad/critique3/parts/'
OUT='/private/tmp/claude-501/s/251297043154/scratchpad/critique3/out/'
_c={}
def L(n):
    if n not in _c: _c[n]=trimesh.load(D+n+'.stl')
    return _c[n]
PRINTED=['Base','BearingCap','PanHub','PanHead','TiltStrap','Yoke']
REF=['Bearing','PanServo','TiltServo','OAKD','OAKDmesh','BusPlugs','USBplug']
TILT_Z=107.2
def rot_tilt(tilt):
    # tilt positive = nose up = negative rotation about +Y
    return trimesh.transformations.rotation_matrix(np.radians(-tilt),[0,1,0],[0,0,TILT_Z])
def rot_pan(deg):
    return trimesh.transformations.rotation_matrix(np.radians(deg),[0,0,1],[0,0,0])
import manifold3d as mf
from scipy.spatial import cKDTree
def to_mf(m):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32), tri_verts=np.asarray(m.faces,np.uint32)))
def inter_vol(a,b):
    return (to_mf(a)^to_mf(b)).volume()
def inter_mesh(a,b):
    r=(to_mf(a)^to_mf(b)).to_mesh()
    return trimesh.Trimesh(r.vert_properties[:,:3], r.tri_verts)
def hits(m, o, d):
    o=np.array(o,float); d=np.array(d,float); d/=np.linalg.norm(d)
    out=[]
    for s in (1,-1):
        loc,_,_=m.ray.intersects_location([o],[s*d])
        out+= [float(np.dot(p-o,d)) for p in loc]
    return sorted(set(np.round(out,3)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
COL={'Base':'#888','BearingCap':'#c84','PanHub':'#4a4','PanHead':'#48c','TiltStrap':'#c44','Yoke':'#e90',
     'Bearing':'#aaa','PanServo':'#333','TiltServo':'#333','OAKD':'#0aa','OAKDmesh':'#0aa','BusPlugs':'#f0f','USBplug':'#f0f'}
def sec2d(m, origin, normal):
    normal=np.array(normal,float); ax_i={0:(1,2),1:(0,2),2:(0,1)}[int(np.argmax(np.abs(normal)))]
    s=m.section(plane_origin=origin, plane_normal=normal)
    if s is None: return []
    return [e[:,ax_i] for e in s.discrete]
def section(names, origin, normal, fn, xlim=None, ylim=None, title='', transforms=None, meshes=None):
    fig,ax=plt.subplots(figsize=(10,10))
    for n in names:
        m=(meshes or {}).get(n) or L(n)
        if transforms and n in transforms: m=m.copy(); m.apply_transform(transforms[n])
        for e in sec2d(m,origin,normal): ax.plot(e[:,0],e[:,1],'-',color=COL.get(n,'k'),lw=0.8)
        ax.plot([],[],color=COL.get(n,'k'),label=n)
    ax.set_aspect('equal'); ax.legend(fontsize=7); ax.set_title(title or f'{origin} n={list(normal)}')
    if xlim: ax.set_xlim(xlim)
    if ylim: ax.set_ylim(ylim)
    ax.minorticks_on(); ax.grid(True,which='major',lw=0.4); ax.grid(True,which='minor',lw=0.15)
    fig.savefig(OUT+fn,dpi=110,bbox_inches='tight'); plt.close(fig)
def mindist(a,b,step=0.25,margin=3.0):
    """approx min distance between two meshes using surface samples within the bbox overlap; returns (d, pa, pb)"""
    lo=np.maximum(a.bounds[0],b.bounds[0])-margin; hi=np.minimum(a.bounds[1],b.bounds[1])+margin
    if np.any(lo>hi): return (np.inf,None,None)
    def crop_samples(m):
        box=trimesh.creation.box(bounds=[lo,hi])
        # sample whole mesh but keep in box
        tri=m.triangles; c=tri.mean(1); keep=np.all((c>lo-5)&(c<hi+5),1)
        if not keep.any(): return np.zeros((0,3))
        sm=trimesh.Trimesh(*trimesh.remesh.subdivide_to_size(m.vertices, m.faces[keep], max_edge=step)) if keep.sum()<400000 else m
        p=sm.vertices; return p[np.all((p>lo)&(p<hi),1)]
    pa=crop_samples(a); pb=crop_samples(b)
    if len(pa)==0 or len(pb)==0: return (np.inf,None,None)
    t=cKDTree(pb); d,i=t.query(pa)
    k=np.argmin(d); return d[k],pa[k],pb[i[k]]
