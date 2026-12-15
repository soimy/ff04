"""Normalise the 22 build-plate meshes. Run in a regular CPython environment."""
from pathlib import Path
import sys, json, hashlib
import numpy as np
import trimesh as tm
import manifold3d as mf

ROOT = Path(__file__).resolve().parents[2]
# The orientation table uses the original part order. Refuse missing or
# substituted meshes before the indices can refer to different parts.
ORIGINAL = ROOT / 'original'
MANIFEST = json.loads((ORIGINAL / 'inventory.json').read_text())
FILES = [ORIGINAL / 'FF04MOD+BLOCK+I' / entry['file'] for entry in MANIFEST]
if len(FILES) != 22 or [row['index'] for row in MANIFEST] != list(range(22)):
    raise SystemExit('Unexpected mesh inventory. See original/README.md.')
for f, row in zip(FILES, MANIFEST):
    if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest() != row['sha256']:
        raise SystemExit(f'Missing or changed mesh: {f.name}. See original/README.md.')
WORK = Path(sys.argv[1]).resolve()
WORK.mkdir(exist_ok=True,parents=True)
# Counteract the roll of each print on its plate. Local origins are the min corner.
ROLL = {1:-4,3:-27.73365,4:-40,9:-21.611344,15:10.137433,16:-35,18:-32.451048,
        19:-28.618215,20:-22.233374,21:-45}
# Each string gives world X,Y,Z as signed local axes. Uppercase denotes minus.
# Base underside Z=0, GPU fans toward -Y. Heights are NOT summed bounding boxes.
POSE = {
    0:('xyz',0,0,0), 1:('yZX',10.2,58.023,233.07), 2:('yxZ',9.5,9.5,359.8),
    3:('xyz',0,0,209), 4:('YzX',153,10,348), 5:('zYx',-5.65,68,236.2),
    6:('ZYX',176.85,35,170.85), 7:('zyX',160.79,4,170.78798),
    8:('YZx',195.98,100,44.95), 9:('xyz',0,0,209),10:('xYZ',10.1,51.9,43.5),
    11:('xyz',10.2,68,32), 12:('xyz',4.2,58.2,214), 13:('yXz',9.5,140.5,355.8),
    14:('XyZ',195,58.2,346),15:('Xzy',189.9,51.97,211),
    16:('yXz',0,150,348),17:('yxZ',12,86.5,358.1),18:('Zyx',128.4,2.3,239.64),
    19:('xyz',0,0,44),20:('xyz',0,0,44),21:('YzX',153,10,348)
}
def transform(i):
    r,*p=POSE[i]
    a=np.array([np.eye(3)['xyz'.index(c.lower())]*(-1 if c.isupper() else 1) for c in r])
    assert np.linalg.det(a)>0,r
    return np.c_[a,p]
def cube(lo,hi):
    return mf.Manifold.cube(np.subtract(hi,lo)).translate(lo)
def unite(parts):
    return mf.Manifold.batch_boolean(parts,mf.OpType.Add)
def save(name,model,tol=0.002):
    solid=model.simplify(tol)
    assert solid.status()==mf.Error.NoError
    parts=[s for s in solid.decompose() if abs(s.volume())>0.0001]
    if len(parts)!=1:print('components',name,[round(q.volume(),4) for q in parts])
    geom=parts[0].to_mesh64()
    m=tm.Trimesh(np.array(geom.vert_properties[:,:3]),np.array(geom.tri_verts),process=False)
    # Only regularise float32 STL chatter on large datum faces. Do not round
    # arbitrary curved faces, which can fold the small fillets in the IO models.
    v=m.vertices.copy()
    for j in range(3):
        q=v[:,j]; near=np.abs(q-np.round(q,2))<.00013
        q[near]=np.round(q[near],2)
    snap=mf.Manifold(mf.Mesh64(np.array(v),np.array(m.faces,dtype=np.uint64)))
    if snap.status()==mf.Error.NoError:
        mesh=snap.simplify(.00025).to_mesh64()
        m=tm.Trimesh(mesh.vert_properties[:,:3],mesh.tri_verts,process=False)
    print(name,len(m.faces),round(m.volume,2),m.is_volume,flush=True)
    # Keep coordinates as doubles until after conversion to BRep.
    (WORK/(name+'.json')).write_text(json.dumps([m.vertices.tolist(),m.faces.tolist()]))
    m.export(WORK/(name+'.stl'))

def run():
    src={}; meta=[]
    for i,f in enumerate(FILES):
        m=tm.load_mesh(f)
        m.apply_transform(tm.transformations.rotation_matrix(np.deg2rad(-ROLL.get(i,0)),[0,0,1]))
        offset=m.bounds[0].copy()
        m.apply_translation(-offset)
        size=m.extents.round(4).tolist()
        if i==20:
            # The older alternative has up to 0.002 mm of tab interference after
            # reversing the slicer roll. Give the two affected tongues 0.08 mm.
            v=m.vertices.copy()
            for x,lo,hi in [(7,80.7,99.8),(193,69.2,89.8)]:
                flag=(v[:,2]>169.99) & (abs(v[:,0]-x)<3.1)
                v[flag & (abs(v[:,1]-lo)<.02),1]=lo+.08
                v[flag & (abs(v[:,1]-hi)<.02),1]=hi-.08
            m.vertices=v
        raw=mf.Manifold(mf.Mesh64(np.array(m.vertices),np.array(m.faces,dtype=np.uint64)))
        assert raw.status()==mf.Error.NoError
        shells=sorted(raw.decompose(),key=lambda q:-abs(q.volume()))
        src[i]=shells
        meta.append(dict(index=i,file=f.name,triangles=len(m.faces),
            sha256=hashlib.sha256(f.read_bytes()).hexdigest(),print_roll=ROLL.get(i,0),
            rotated_min=offset.tolist(),local_size=size,
            local_to_case=transform(i).tolist(),source_volume=round(m.volume,3)))
    (WORK/'inventory.json').write_text(json.dumps(meta,indent=2))
    for i,parts in src.items():
        solid=parts[0]
        if i==1:
            # The flat cores are redrawn in Sketcher. Recover the original cable clip.
            save('LowerClip',parts[1].transform(transform(1)).translate((-1.6,0,0)),.012)
        elif i==15:
            # Solid 1 is the cable shelf. 2..5 are four different spring clips.
            for k in range(2,6): save(f'UpperClip{k-1}',parts[k].transform(transform(15)),.012)
        elif i==7:
            # Close the 0.037 mm gap between the first lug and the body.
            solid=unite(parts[:2]+[cube([14.30,8.16,.18],[14.60,12.84,7.78])])
            save('P07',solid,.009)
        elif i==10:
            # Retain the complex power inlet. The GPU end is rebuilt from measured datums.
            save('AC',solid ^ cube([116,-1,-1],[182,45,16]),.003)
        elif i==5:
            # Extra shells are the paint mask. Keep the mechanical clip.
            save('P05',solid,.006)
        elif i in (16,11,13,17):
            pass  # Analytical rebuild in FreeCAD
        else:
            save('P%02d'%i,solid,{4:.012,6:.008,19:.005,20:.01,21:.018}.get(i,.002))
if __name__=='__main__':run()
