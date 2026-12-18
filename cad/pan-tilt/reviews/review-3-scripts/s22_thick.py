from common import *
from scipy.cluster.hierarchy import fcluster, linkage
for n in PRINTED:
    m=L(n)
    N=int(min(150000, m.area/0.3))
    p,fi=trimesh.sample.sample_surface(m,N,seed=1)
    nr=m.face_normals[fi]; o=p-nr*1e-3
    loc,ir,it=m.ray.intersects_location(o,-nr,multiple_hits=False)
    t=np.full(len(p),np.nan); t[ir]=np.linalg.norm(loc-o[ir],axis=1)
    thin=(t<1.15)
    pts=p[thin]; tt=t[thin]
    print(f'{n}: samples {N}, thin(<1.15) {thin.sum()}')
    if len(pts)<5: continue
    # cluster by proximity
    tr=cKDTree(pts); 
    from scipy.sparse.csgraph import connected_components
    pairs=tr.query_pairs(1.0,output_type='ndarray')
    import scipy.sparse as sp
    A=sp.coo_matrix((np.ones(len(pairs)),(pairs[:,0],pairs[:,1])),shape=(len(pts),len(pts)))
    nc,lab=connected_components(A,directed=False)
    cl=[]
    for c in range(nc):
        idx=lab==c
        if idx.sum()<4: continue
        cl.append((idx.sum(),np.median(tt[idx]),tt[idx].min(),pts[idx].min(0),pts[idx].max(0)))
    for s,med,mn,lo,hi in sorted(cl,key=lambda x:-x[0])[:15]:
        print(f'   n{s:5d} t_med {med:.2f} t_min {mn:.2f}  {np.round(lo,1)} .. {np.round(hi,1)}')
