"""Orient, verify and compare individual FF04 print meshes."""
from ff04_paths import ORIGINAL
import numpy as np
import json,itertools,io
import trimesh as tm
import manifold3d as mf

meta=json.loads((ORIGINAL/'inventory.json').read_text())

def as_solid(m):
    s=mf.Manifold(mf.Mesh64(np.array(m.vertices),np.array(m.faces,dtype=np.uint64)))
    assert s.status()==mf.Error.NoError
    return s
def from_solid(s):
    q=s.to_mesh64()
    return tm.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False)
def place(m,key,src):
    # Reproduce the build-plate rotations, but put the new mesh at the origin.
    rot=np.eye(3)
    if src in [p['file'] for p in meta]:
        row=next(p for p in meta if p['file']==src)
        rot=tm.transformations.rotation_matrix(np.deg2rad(row['print_roll']),[0,0,1])[:3,:3]@np.array(row['local_to_case'])[:,:3].T
    if key.startswith('T1'):rot=np.array([[0,0,-1],[0,1,0],[1,0,0]])
    M=np.eye(4);M[:3,:3]=rot
    M[:3,3]=-(m.vertices@rot.T).min(axis=0)
    return M
def printable(m,key,src,sub,out):
    path=out/sub/(key+'.stl')
    path.parent.mkdir(exist_ok=True,parents=True)
    for tol in [0,.0002,.001,.003,.006,.01,.015,.02]:
        q=from_solid(as_solid(m).simplify(tol)) if tol else m.copy()
        M=place(q,key,src)
        q.apply_transform(M)
        data=q.export(file_type='stl')
        v=tm.load_mesh(io.BytesIO(data),file_type='stl')
        if v.is_volume and v.body_count==1 and min(v.area_faces)>0 and abs(v.volume/m.volume-1)<.0008:
            path.write_bytes(data)
            v=tm.load_mesh(path)
            assert v.is_watertight and v.is_winding_consistent and v.volume>0
            assert v.bounds[0,2]>-.0001 and max(v.extents[:2])<256
            dims=v.extents.round(3).tolist()
            v.apply_transform(np.linalg.inv(M))
            return v,dict(print_size=dims,mesh_tolerance=tol,volume=round(v.volume,3),triangles=len(v.faces),
                          file=path.relative_to(out).as_posix())
    raise ValueError('Open or collapsed STL after export: '+key)

def check(D,items):
    overlaps=[]
    for a,b in itertools.combinations(items,2):
        t=D[a]^D[b]
        assert t.status()==mf.Error.NoError
        if t.volume()>1e-4:
            overlaps.append([a,b,round(t.volume(),6),np.round(t.bounding_box(),4).tolist()])
    return overlaps
