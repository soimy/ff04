"""FreeCAD Python, no GUI. Sew recovered surfaces and verify each intermediate solid."""
import FreeCAD as App, Part
from pathlib import Path
import json, sys, time
work=Path(sys.argv[1]).resolve()
def rebuild(name):
    t=time.time()
    v,f=json.loads((work/(name+'.json')).read_text())
    b=Part.Shape()
    b.makeShapeFromMesh(([App.Vector(*row) for row in v],list(map(tuple,f))),0.000001,True)
    shells=sorted(b.Shells,key=lambda s:-s.Area)
    core=Part.makeSolid(shells[0])
    solid=core.removeSplitter()
    if not solid.isValid():solid=core
    print(name,len(f),len(solid.Faces),len(shells),solid.isClosed(),solid.isValid(),round(solid.Volume,3),round(time.time()-t,1),flush=True)
    if solid.isValid() and solid.isClosed() and solid.Volume>0:
        solid.exportBrep(str(work/(name+'.brep')))
    else:
        raise ValueError('invalid recovery '+name)
if __name__=='__main__':
    names=sys.argv[2:] or sorted(p.stem for p in work.glob('*.json') if p.stem!='inventory')
    for name in names:
        rebuild(name)
