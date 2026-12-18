from common import *
import xml.etree.ElementTree as ET, pickle
ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
root=ET.parse('/private/tmp/claude-501/s/251297043154/scratchpad/critique3/3mfx/3D/3dmodel.model').getroot()
objs={}
for o in root.find('m:resources',ns).findall('m:object',ns):
    mesh=o.find('m:mesh',ns)
    if mesh is None: continue
    V=np.array([[float(v.get('x')),float(v.get('y')),float(v.get('z'))] for v in mesh.find('m:vertices',ns)])
    F=np.array([[int(t.get('v1')),int(t.get('v2')),int(t.get('v3'))] for t in mesh.find('m:triangles',ns)])
    objs[o.get('id')]=(o.get('name'),V,F)
items=root.find('m:build',ns).findall('m:item',ns)
out={}
for it in items:
    name,V,F=objs[it.get('objectid')]
    tr=it.get('transform')
    if tr:
        a=np.array([float(x) for x in tr.split()]).reshape(4,3)
        V=V@a[:3]+a[3]
    m=trimesh.Trimesh(V,F,process=False)
    out[name]=m
    print(name,'extent',np.round(m.extents,2),'zmin',round(m.bounds[0][2],3),'vol',round(m.volume),'world vol',round(L(name).volume),'world extents',np.round(L(name).extents,2))
pickle.dump(out,open(OUT+'print_meshes.pkl','wb'))
