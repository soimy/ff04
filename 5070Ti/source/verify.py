"""Read back with FreeCAD. Validate the 5070 Ti parts, never overwrite the deliverable."""
import FreeCAD as App, Part, Sketcher, PartDesign
import sys
from pathlib import Path

def validate(doc):
    parts={}
    for o in doc.Objects:
        assert 'Invalid' not in o.State,(o.Name,o.State,o.getStatusString())
        if 'PartID' not in o.PropertiesList:continue
        assert not o.Shape.isNull() and len(o.Shape.Solids)==1 and o.Shape.isValid(),o.Name
        parts[o.PartID]=o.Shape.Volume
    return parts

def test(path):
    doc=App.openDocument(str(path.resolve()))
    doc.recompute()
    before=validate(doc)
    print(path.name,len(before),'valid parts / coupons',flush=True)
    assert len(before)==22
    assert len([o for o in doc.Objects if getattr(o,'BuildSet',None)=='Main'])==18
    App.closeDocument(doc.Name)

if __name__=='__main__':
    for filename in sys.argv[1:]:test(Path(filename))
