"""Verify native case, check the cutouts and export the common print geometry."""
import FreeCAD as A, Part, PartDesign, Sketcher, MeshPart, Import
from pathlib import Path
import json, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from measurements import COMMON
from ff04_paths import CAD, STEP, CHECKS

work=Path(sys.argv[1]).resolve()
work.mkdir(parents=True,exist_ok=True)
d=A.openDocument(str(CAD/(COMMON+'.FCStd')))
card=A.openDocument(str(CAD/'FF04_RX9070XT_Check.FCStd'))
d.recompute()
assert not [o.Name for o in d.Objects if 'Invalid' in o.State]
items={o.PartID:o for o in d.Objects if 'PartID' in o.PropertiesList}
assert len(items)==25 and len([o for o in items.values() if o.Visibility])==18
def near(x,t):return abs(x-t)<1e-5
def fit_report(case):
    holes=[]
    for i,p in enumerate(card.Probes.Group):
        target=case.VideoPlate if i<6 else case.TopFrame
        if p.Shape.common(target.Shape).Volume>1e-5:holes.append(['I1','I2','I3','I4','E1','E2','T1','T2','T3'][i])
    adapters=[]
    for j,lead in enumerate(card.Adapters.Group):
        for obj in [o for o in case.Objects if 'PartID' in o.PropertiesList and not o.PartID.startswith('T')]:
            if not obj.Shape.BoundBox.intersect(lead.Shape.BoundBox):continue
            v=lead.Shape.common(obj.Shape).Volume
            if v>1e-5:adapters.append([['XTNear','P1','P2'][j],obj.PartID,round(v,4)])
    return dict(failed_3mm_pins=holes,adapter_collisions_mm3=adapters)
r=dict(compatible=fit_report(d))
print('Fit',r,flush=True)
assert r['compatible']==dict(failed_3mm_pins=[],adapter_collisions_mm3=[])
def overlap(o,x,y,z,w,h,l):
    return o.Shape.common(Part.makeBox(w,h,l,A.Vector(x,y,z))).Volume
def sleeve(o,x,y,z,ri,ro,h,axis):
    a=A.Vector(x,y,z)
    first=Part.makeCylinder(ri,h,a,axis)
    outer=Part.makeCylinder(ro,h,a,axis)
    assert o.Shape.common(first).Volume<1e-5
    ring=outer.cut(first)
    assert abs(ring.Volume-ring.common(o.Shape).Volume)<.0001
# Preserve the ITX hole, the housing registration tab, and the case seam screw.
sleeve(d.LowerReturn,20.15,52,197.1,1.8,4.49,6,A.Vector(0,1,0))
for ext in ['', '001']:
    bottom=d.getObject('BottomHoles'+ext)
    top=d.getObject('TwinSocketNotch'+ext)
    assert near(overlap(bottom,4.08,67.08,209,3.84,5.84,5),3.84*5.84*5)
    assert near(overlap(top,4,67,209,4,6,5.2),0)
    sleeve(bottom,7,77,204,1.8,2.99,5,A.Vector(0,0,1))
    sleeve(top,7,77,209,1.8,2.99,5,A.Vector(0,0,1))
r['preserved']=['ITX hole R1.8 at X20.15 Z197.10 and surrounding material to R4.49',
                'key and mortise at X4 Y67','seam screw X7 Y77 ring to R2.99']
for cable,ref in zip(card.Adapters.Group,[d.XTEnvelope,d.TwinPlug,d.TwinPlug001]):
    assert abs(cable.Shape.Volume-ref.Shape.Volume)<1e-5
    assert (cable.Shape.Solids[0].CenterOfMass-ref.Shape.Solids[0].CenterOfMass).Length<1e-5
r['fit_mm']={k:round(getattr(d.Fit,k).Value,4) for k in ['StartZ','EndZ','Span','SeamY','ReturnY','XTNear','FirstSocket','SecondSocket','Pitch','Outboard','RearOverhang','PlugWidth','TabX','TabZ','CaseWidth','CaseDepth','CaseHeight']}
# Confirm why the XT-only routing step matters, independent of the proposed path.
r['straight_XT_envelope_overlap_mm3']=round(overlap(d.LowerReturn,14.65,52,199.95,40.35,13.5,18.5),4)
assert r['straight_XT_envelope_overlap_mm3']>0
print('Hardware OK',r,flush=True)
rows=[]
ex=A.newDocument('ExportCase')
selected=[]
for k,o in items.items():
    assert o.Shape.isValid() and len(o.Shape.Solids)==1 and o.Shape.Solids[0].isClosed(),k
    if o.BuildSet=='Main':
        a=ex.addObject('Part::Feature','Case'+k)
        a.Shape=o.Shape
        a.Label=k
        selected.append(a)
        snap=card.getObject('Frame'+k[:2])
        assert abs(o.Shape.Volume-snap.Shape.Volume)<.001
        assert (o.Shape.Solids[0].CenterOfMass-snap.Shape.Solids[0].CenterOfMass).Length<.001
    rows.append(dict(id=k,source=o.SourceSTL,active=o.BuildSet=='Main',volume=round(o.Shape.Volume,5)))
    MeshPart.meshFromShape(Shape=o.Shape,LinearDeflection=.025,AngularDeflection=.12,Relative=False).write(str(work/(k+'.stl')))
for obj in d.Reference.Group:
    MeshPart.meshFromShape(Shape=obj.Shape,LinearDeflection=.025,AngularDeflection=.12,Relative=False).write(str(work/('REF_'+obj.Name+'.stl')))
(work/'parts.json').write_text(json.dumps(rows,indent=2))
ex.recompute()
STEP.mkdir(parents=True,exist_ok=True)
path=str(STEP/(COMMON+'.step'))
Import.export(selected,path)
res=Part.read(path)
assert res.isValid() and len(res.Solids)==len(selected)==18
r['step_parts']=len(selected)
r['step_volume_error_mm3']=round(abs(sum(o.Shape.Volume for o in selected)-sum(b.Volume for b in res.Solids)),5)
assert r['step_volume_error_mm3']<1
print('STEP',r['step_parts'],r['step_volume_error_mm3'],flush=True)
d.Fit.XTNear=165.2
d.Fit.Outboard=9
d.recompute()
assert near(d.Fit.StartZ.Value,194.45) and near(d.XTEnvelope.Shape.BoundBox.XMin,-13)
assert near(d.XTTick.Shape.BoundBox.Center.z,165.2)
assert all(len(o.Shape.Solids)==1 and o.Shape.isValid() for o in items.values())
assert not [o.Name for o in d.Objects if 'Invalid' in o.State]
r['edit_test']='PASS, changed XTNear and Outboard in memory only'
CHECKS.mkdir(parents=True,exist_ok=True)
(CHECKS/'case_checks.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print('PASS')
