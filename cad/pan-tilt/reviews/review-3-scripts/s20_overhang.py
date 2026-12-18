from common import *
import pickle, itertools
PM=pickle.load(open(OUT+'print_meshes.pkl','rb'))
rots=[]
for perm in itertools.permutations(range(3)):
    for s in itertools.product([1,-1],repeat=3):
        R=np.zeros((3,3))
        for i,(p,sg) in enumerate(zip(perm,s)): R[i,p]=sg
        if np.linalg.det(R)>0: rots.append(R)
res={}
for name,pm in PM.items():
    w=L(name); tr=cKDTree(pm.vertices[::7])
    best=None
    samp=w.vertices[::50]
    for R in rots:
        q=samp@R.T; t=pm.bounds[0]-(w.vertices@R.T).min(0)
        d,_=tr.query(q+t); sc=np.mean(d)
        if best is None or sc<best[0]: best=(sc,R,t)
    sc,R,t=best; res[name]=(R,t)
    print(name,'fit',round(sc,3),'print-down (world dir of print -Z):',np.round(-R[2],0))
    # overhangs
    n=pm.face_normals; c=pm.triangles_center; A=pm.area_faces
    down=(n[:,2]< -0.7071)&(c[:,2]>0.15)
    if not down.any(): print('  no overhang faces'); continue
    sub=np.where(down)[0]
    # connected components among overhang faces
    adj=pm.face_adjacency
    mask=down[adj[:,0]]&down[adj[:,1]]
    import networkx as nx
    G=nx.Graph(); G.add_nodes_from(sub); G.add_edges_from(adj[mask])
    comps=sorted(nx.connected_components(G),key=lambda s:-A[list(s)].sum())
    Rinv=R.T
    for cpn in comps[:14]:
        idx=np.array(list(cpn)); area=A[idx].sum()
        if area<1.0: continue
        flat=np.sum(A[idx][n[idx,2]<-0.995])
        pb=pm.triangles[idx].reshape(-1,3)
        wpts=(pb-t)@R  # world
        lo=wpts.min(0); hi=wpts.max(0)
        print(f'  overhang area {area:7.1f} mm2 (flat {flat:6.1f}) print z {pb[:,2].min():.1f}-{pb[:,2].max():.1f} | world bbox {np.round(lo,1)} .. {np.round(hi,1)}')
pickle.dump(res,open(OUT+'print_xforms.pkl','wb'))
