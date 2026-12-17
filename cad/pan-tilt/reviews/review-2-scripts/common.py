import trimesh, numpy as np, os
D='/private/tmp/claude-501/-Users-brianerickson-projects-can2/289630fb-330c-4bb4-b0b0-793e8ddd3425/scratchpad/critique2/parts/'
SO='/private/tmp/claude-501/-Users-brianerickson-projects-can2/289630fb-330c-4bb4-b0b0-793e8ddd3425/scratchpad/so-arm/so_arm_description/meshes/'
OUT='/private/tmp/claude-501/-Users-brianerickson-projects-can2/289630fb-330c-4bb4-b0b0-793e8ddd3425/scratchpad/critique2/out/'
_c={}
def L(n):
    if n not in _c: _c[n]=trimesh.load(D+n+'.stl')
    return _c[n]
PRINTED=['Base','BearingCap','PanHub','RaceClamp','PanHead','TiltStrap','Yoke']
REF=['Bearing','PanServo','TiltServo','OAKD','OAKDmesh','BusPlugs','USBplug']
TILT_Z=107.2
def rot_tilt(deg):
    # rotation about axis through (0,0,107.2) along Y
    return trimesh.transformations.rotation_matrix(np.radians(deg),[0,1,0],[0,0,TILT_Z])
def rot_pan(deg):
    return trimesh.transformations.rotation_matrix(np.radians(deg),[0,0,1],[0,0,0])
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
COL={'Base':'#888','BearingCap':'#c84','PanHub':'#4a4','RaceClamp':'#a4a','PanHead':'#48c','TiltStrap':'#c44','Yoke':'#e90',
     'Bearing':'#aaa','PanServo':'#333','TiltServo':'#333','OAKD':'#0aa','OAKDmesh':'#0aa','BusPlugs':'#f0f','USBplug':'#f0f'}
def section(names, origin, normal, fn, xlim=None, ylim=None, title='', transforms=None, grid=1.0):
    """plot sections; 2D axes: for normal Y -> (X,Z); normal X -> (Y,Z); normal Z -> (X,Y)"""
    normal=np.array(normal,float); ax_i={0:(1,2),1:(0,2),2:(0,1)}[int(np.argmax(np.abs(normal)))]
    fig,ax=plt.subplots(figsize=(10,10))
    for n in names:
        m=L(n)
        if transforms and n in transforms: m=m.copy(); m.apply_transform(transforms[n])
        s=m.section(plane_origin=origin, plane_normal=normal)
        if s is None: continue
        for e in s.discrete:
            ax.plot(e[:,ax_i[0]],e[:,ax_i[1]],'-',color=COL.get(n,'k'),lw=0.8)
        ax.plot([],[],color=COL.get(n,'k'),label=n)
    ax.set_aspect('equal'); ax.legend(fontsize=7); ax.set_title(title or f'{origin} n={normal.tolist()}')
    if xlim: ax.set_xlim(xlim)
    if ylim: ax.set_ylim(ylim)
    ax.minorticks_on(); ax.grid(True,which='major',lw=0.4); ax.grid(True,which='minor',lw=0.15)
    fig.savefig(OUT+fn,dpi=110,bbox_inches='tight'); plt.close(fig)
def sec2d(m, origin, normal):
    normal=np.array(normal,float); ax_i={0:(1,2),1:(0,2),2:(0,1)}[int(np.argmax(np.abs(normal)))]
    s=m.section(plane_origin=origin, plane_normal=normal)
    if s is None: return []
    return [e[:,ax_i] for e in s.discrete]
import manifold3d as mf
from scipy.spatial import cKDTree
def to_mf(m):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32), tri_verts=np.asarray(m.faces,np.uint32)))
def inter_vol(a,b):
    return (to_mf(a)^to_mf(b)).volume()
def samples(m, d=0.4):
    n=int(m.area/(d*d))+1000
    p,_=trimesh.sample.sample_surface_even(m, n) if False else trimesh.sample.sample_surface(m,n)
    return np.vstack([p,m.vertices])
def hits(n, o, d):
    """sorted ray-parameter hits of a line (both directions) with part n"""
    m=L(n); o=np.array(o,float); d=np.array(d,float); d/=np.linalg.norm(d)
    out=[]
    for s in (1,-1):
        loc,_,_=m.ray.intersects_location([o],[s*d])
        out+= [float(np.dot(p-o,d)) for p in loc]
    return sorted(set(np.round(out,3)))
def zline(names,x,y):
    for n in names:
        h=hits(n,[x,y,0],[0,0,1])
        if h: print(f'  {n:10s} z-hits at ({x},{y}):',h)
def thickness(m, n=20000, seed=0):
    """ray-cast wall thickness from surface samples along -normal; returns pts, thickness"""
    p,fi=trimesh.sample.sample_surface(m,n,seed=seed)
    nr=m.face_normals[fi]
    o=p-nr*1e-3
    loc,ir,it=m.ray.intersects_location(o,-nr,multiple_hits=False)
    t=np.full(len(p),np.nan)
    t[ir]=np.linalg.norm(loc-o[ir],axis=1)
    return p,t
