"""Read back the CAD, export only the selected print set, then verify its STEP."""
import FreeCAD as App, Part, Import, Sketcher, PartDesign
from pathlib import Path
import sys,zipfile
work=Path(sys.argv[1]).resolve()
stem='FF04_PRIME_5070Ti'
src=App.openDocument(str(work/(stem+'.FCStd')))
src.recompute()
selected=[o for o in src.Objects if 'PartID' in o.PropertiesList and o.BuildSet=='Main']
assert len(selected)==18
assert all('Invalid' not in o.State for o in src.Objects)
exchange=App.newDocument('Export')
shapes=[]
for f in sorted(selected,key=lambda obj:obj.PartID):
    obj=exchange.addObject('Part::Feature','P'+f.PartID)
    obj.Label=f.PartID
    obj.Shape=f.Shape
    assert obj.Shape.isValid() and len(obj.Shape.Solids)==1
    shapes.append(obj)
exchange.recompute()
mass=sum(obj.Shape.Volume for obj in shapes)
path=work/(stem+'.step')
print('Exporting',len(shapes),mass,flush=True)
Import.export(shapes,str(path))
App.closeDocument(exchange.Name)
App.closeDocument(src.Name)
r=Part.read(str(path))
print('STEP',len(r.Solids),r.Volume,r.BoundBox,flush=True)
assert len(r.Solids)==len(shapes)
assert abs(r.Volume-mass)<1.0
assert all(s.isValid() for s in r.Solids)
with zipfile.ZipFile(work/(stem+'.step.zip'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
    archive.write(path,path.name)
print('PASS',flush=True)
