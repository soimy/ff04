"""Verify native case, check the cutouts and export the common print geometry."""
import FreeCAD as A, Part, PartDesign, Sketcher, MeshPart, Import
from pathlib import Path
from itertools import combinations
import json, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from measurements import COMMON
from check_airflow import inspect_airflow
from ff04_paths import CAD, STEP, CHECKS

work=Path(sys.argv[1]).resolve()
work.mkdir(parents=True,exist_ok=True)
d=A.openDocument(str(CAD/(COMMON+'.FCStd')))
card=A.openDocument(str(CAD/'FF04_RX9070_Check.FCStd'))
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
            if v>1e-5:adapters.append([['P1','P2'][j],obj.PartID,round(v,4)])
    return dict(failed_3mm_pins=holes,adapter_collisions_mm3=adapters)
r=dict(model='PRIME RX 9070 OC',compatible=fit_report(d))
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
assert len(card.Adapters.Group)==2 and not d.getObject('XTEnvelope')
for cable,ref in zip(card.Adapters.Group,[d.TwinPlug,d.TwinPlug001]):
    assert abs(cable.Shape.Volume-ref.Shape.Volume)<1e-5
    assert (cable.Shape.Solids[0].CenterOfMass-ref.Shape.Solids[0].CenterOfMass).Length<1e-5
r['fit_mm']={k:round(getattr(d.Fit,k).Value,4) for k in ['StartZ','EndZ','Span','EndMargin','ReturnY','SpineStartZ','SpineEndZ','XTNear','FirstSocket','SecondSocket','Pitch','Outboard','RearOverhang','PlugWidth','TabX','TabZ','CaseWidth','CaseDepth','CaseHeight']}
def bounds(shape):
    bb=shape.BoundBox
    return [round(v,4) for v in (bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax)]

def check_side_window():
    # Measure the finished walls, not just the dimensions of the cutting tools.
    p1,p2=[o.Shape.BoundBox for o in [d.TwinPlug,d.TwinPlug001]]
    clearance=d.Fit.EndMargin.Value
    start,end=p1.ZMin-clearance,p2.ZMax+clearance
    rear=max(p1.YMax,p2.YMax)+clearance
    x,skin=d.Fit.LeftX.Value,d.Fit.Skin.Value
    def solid(o,y,z,width,height):
        assert near(overlap(o,x,y,z,skin,width,height),skin*width*height),(o.Name,y,z)
    for ext in ['', '001']:
        low=d.getObject('BottomHoles'+ext)
        high=d.getObject('TwinSocketNotch'+ext)
        slot=d.getObject('LeftReturn'+ext).Shape.BoundBox
        assert near(slot.ZMin,max(270,end+5)) and near(slot.ZMax,333.25)
        assert near(slot.YMin,63.95) and near(slot.YMax,74.25)
        assert near(overlap(high,x,52,start,10-x,rear-52,end-start),0)
        solid(low,52,195,14,14)
        solid(high,52,209,14,start-209)
        solid(high,rear,start,1,end-start)
        solid(high,52,end,22,slot.ZMin-end)
        assert near(overlap(high,x,65,slot.ZMin+5,skin,8,slot.ZLength-10),0)
        for plug in (d.TwinPlug,d.TwinPlug001):
            assert near(high.Shape.distToShape(plug.Shape)[0],clearance)
    for edge,z in [(d.GaugeLow,start),(d.GaugeHigh,end)]:
        bb=edge.Shape.BoundBox
        assert near((bb.ZMax if edge==d.GaugeLow else bb.ZMin)+d.Fit.PortPlane.Value,z)
    return dict(z_mm=[round(start,4),round(end,4)],rear_y_mm=round(rear,4),
                upper_slot_z_mm=[round(slot.ZMin,4),round(slot.ZMax,4)],
                web_z_mm=round(slot.ZMin-end,4),clearance_mm=clearance,
                shells=['08','09','A1','A2'],gauge='T1')

r['power_window']=check_side_window()
assert r['power_window']['z_mm']==[217.95,260.45] and near(d.Fit.ReturnY.Value,67.5)

# App::Part keeps the visible children ready for a single Space toggle.
hardware=[d.SFX,d.ITX,d.CpuCooler,d.PlugSpace]
for part in [d.GPU9070]+hardware:
    assert not part.Visibility and part.Shape.isValid() and part.Shape.Solids,part.Name
    assert all(s.isClosed() and s.Volume>0 for s in part.Shape.Solids),part.Name
gpu=[o for g in card.Card.Group for o in g.Group if o.Visibility]
assert len(gpu)==sum(len(g.Group) for g in d.GPU9070.Group)
for src in gpu:
    dst=d.getObject('GPU'+src.Name)
    assert dst.Visibility and bounds(src.Shape)==bounds(dst.Shape),src.Name
    assert near(src.Shape.Volume,dst.Shape.Volume),src.Name
r['airflow']=inspect_airflow(d,bounds)
assert bounds(d.ITXPCB.Shape)==[13.8,64,37.26,183.8,65.6,207.26]
assert bounds(d.CpuCooler.Shape)==[40,73.6,55,160,140.6,175]
clashes=[]
fixed=[obj for k,obj in items.items() if not k.startswith('T')]
for a,b in combinations(fixed+[d.TwinPlug,d.TwinPlug001,d.GPU9070]+hardware,2):
    if b not in hardware or not a.Shape.BoundBox.intersect(b.Shape.BoundBox):continue
    vol=a.Shape.common(b.Shape).Volume
    if vol>1e-5:clashes.append([a.Name,b.Name,round(vol,5)])
r['references']=dict(hidden=[o.Name for o in [d.GPU9070]+hardware],
                     gpu_features=len(gpu),gpu_solids=len(d.GPU9070.Shape.Solids),
                     bounds_mm={o.Name:bounds(o.Shape) for o in [d.GPU9070,d.SFX,d.ITXPCB,d.CpuCooler,d.PlugSpace]},
                     intersections_mm3=clashes)
assert not clashes,clashes
# Regression only. The XT clearance model has no ITX board in its frame.
# Check its actual stepped lead against the ITX PCB as well as a straight alternative.
xt_case=A.openDocument(str(CAD/'FF04_RX9070XT_Check.FCStd'))
third=xt_case.Adapters.Group[0].Shape
straight=overlap(d.LowerReturn,14.65,52,third.BoundBox.ZMin,40.35,13.5,third.BoundBox.ZLength)
stepped=third.common(d.ITXPCB.Shape).Volume
assert straight>0 and stepped>0
xt_shell={k:round(third.common(o.Shape).Volume,4) for k,o in items.items() if k[:2] in ('08','09','A1','A2')}
assert all(v>0 for v in xt_shell.values())
r['xt_clearance']=dict(supported=False,third_vs_shell_mm3=xt_shell,straight_lower_spine_mm3=round(straight,4),
                      stepped_ITX_PCB_mm3=round(stepped,4))
A.closeDocument(xt_case.Name)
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
# Keep simple watertight clearance meshes for the print round trip only.
# The detailed reference assemblies above never enter the print/STEP selection.
refs={obj.Name:obj.Shape for obj in d.Reference.Group}
bb=d.SFX.Shape.BoundBox
refs['PowerUnit']=Part.makeBox(bb.XLength,bb.YLength,bb.ZLength,A.Vector(bb.XMin,bb.YMin,bb.ZMin))
refs['Shroud']=Part.makeBox(d.Fit.CardWidth.Value-13,d.Fit.CardThickness.Value,d.Fit.CardLength.Value,
                           A.Vector(d.Fit.EdgeX.Value,d.Fit.FanY.Value,d.Fit.PortPlane.Value))
refs['Fingers']=Part.makeBox(13,1.6,86,A.Vector(113,45.8,d.Fit.PortPlane.Value+46))
for name,shape in refs.items():
    MeshPart.meshFromShape(Shape=shape,LinearDeflection=.025,AngularDeflection=.12,Relative=False).write(str(work/('REF_'+name+'.stl')))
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
# A different socket location can put the 67 mm fan frame on the bottom ledge.
d.Fit.CpuZ=113.5
d.recompute()
risk=d.CpuCooler.Shape.common(d.BottomHoles.Shape).Volume
assert risk>0
r['alternate_cpu_position']=dict(CpuZ=113.5,CoolerHeight=67,screen_lower_shell_mm3=round(risk,4))
d.Fit.CpuX=102
d.Fit.CoolerHeight=72
d.Fit.FirstSocket=185.2
d.Fit.XTNear=164.2
d.Fit.SecondSocket=211.7
d.Fit.RearOverhang=15.5
d.Fit.Outboard=9
d.recompute()
assert near(d.Fit.StartZ.Value,217.45) and near(d.TwinPlug.Shape.BoundBox.XMin,-13)
assert near(d.TwinPlug.Shape.BoundBox.Center.z,228.7)
assert bounds(d.CpuCooler.Shape)==[42,73.6,53.5,162,145.6,173.5]
assert near(d.CpuSocket.Shape.BoundBox.Center.x,102) and near(d.CpuSocket.Shape.BoundBox.Center.z,113.5)
assert near(d.XTTick.Shape.BoundBox.Center.z,164.2)
assert check_side_window()['web_z_mm']==5
assert all(len(o.Shape.Solids)==1 and o.Shape.isValid() for o in items.values())
assert not [o.Name for o in d.Objects if 'Invalid' in o.State]
r['edit_test']='PASS, changed CpuX, CpuZ, CoolerHeight, FirstSocket, SecondSocket, XTNear, RearOverhang and Outboard in memory only'
CHECKS.mkdir(parents=True,exist_ok=True)
(CHECKS/'case_checks.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print('PASS')
