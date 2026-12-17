"""Re-open the files on disk and run BRep interference, seat and parameter checks."""
import FreeCAD as A, Part
from pathlib import Path
from itertools import combinations, product
import json,math,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from measurements import READINGS, RX, XT_NEAR, COMMON, PLUG_WIDTH
xt='--xt' in sys.argv
model='RX9070XT' if xt else 'RX9070'
zs=([XT_NEAR] if xt else [])+[RX['FirstSocket'],RX['SecondSocket']]

from ff04_paths import CAD, STEP, CHECKS
name='PRIME_'+model+'_O16G'
d=A.openDocument(str(CAD/(name+'.FCStd')))
e=A.openDocument(str(CAD/('FF04_'+model+'_Check.FCStd')))
def parts(doc):
    doc.recompute()
    assert not [o.Name for o in doc.Objects if 'Invalid' in o.State]
    # Exclude the hidden blanks and cutters linked from the two finished panels.
    return [o for g in doc.Card.Group for o in g.Group if o.Visibility]
def bounds(s):
    b=s.BoundBox
    return [round(x,5) for x in (b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax)]
def inspect(s):
    solids=s.Solids
    assert s.isValid() and all(a.isClosed() and a.Volume>0 for a in solids)
    return dict(bounds=bounds(s),solids=len(solids),sum_volume=round(sum(a.Volume for a in solids),5))
def collide(a,b):
    return min(a.XMax-b.XMin,b.XMax-a.XMin,a.YMax-b.YMin,b.YMax-a.YMin,a.ZMax-b.ZMin,b.ZMax-a.ZMin)>1e-6

def check_shroud(doc):
    # Probe the web between ribs and the open bay behind the I/O hardware.
    def inside(obj,x,y,z):
        return obj.Shape.isInside(A.Vector(x,y,RX['SeatZ']+z),1e-6,False)
    for panel,z in [(doc.PortGrille,5.1),(doc.TailGrille,310.1)]:
        assert len(panel.Shape.Solids)==1
        assert all(inside(panel,18,10.4+4.25*i,z) for i in range(9))
        assert all(inside(panel,x,10.4,z) for x in (12,56,96))
    assert inside(doc.PortGrille,107,27,5.1)
    assert not inside(doc.PortGrille,56,27,5.1)
    assert inside(doc.TailGrille,56,27,310.1)
    # The PCIe edge has a continuous web behind four raised ribs. Only
    # the two windows below the last rib expose the heat sink.
    side=doc.SideRibs
    assert len(side.Shape.Solids)==1
    for z in (10,80,153,220,290):
        for i in range(4):
            gap=6.5+4.25*i
            assert inside(side,110.6,gap,z) and not inside(side,112,gap,z)
            assert inside(side,112,gap+1.8,z)
    for z in (20,80,143,163,220,280):
        assert all(not inside(side,110.6,y,z) for y in (23,30,40))
    for z,depth in [(10,30.5),(153,45.6),(290,49.1)]:
        assert inside(side,110.6,depth-.2,z) and not inside(side,110.6,depth+.2,z)
    # On both rolls the inner land survives while the outer edge recedes.
    for end,direction in [(3.2,1),(312,-1)]:
        for angle in (15,30,45,60,75):
            a=math.radians(angle)
            def on_roll(r,depth):
                return inside(doc.FanCover,10-r*math.cos(a),15.2-r*math.sin(a),end+direction*depth)
            assert on_roll(12,.3) and not on_roll(13.2,.3) and on_roll(13.2,2)

gpu=parts(e)
assert [o.Name for o in parts(d)]==[o.Name for o in gpu]
assert not d.Factory.Visibility
rep=dict(units='mm, mm^3',model=model,case=COMMON,source='9070 XT inferred from 9070 and official side view' if xt else 'RX9070_Measure_实测.pdf',
    measured_9070_mm=READINGS,rx_9070_coordinates=RX,socket_centres_from_io=zs,plug_width_assumed=PLUG_WIDTH,
    card=inspect(d.Card.Shape),assembly_card=inspect(e.Card.Shape),step=inspect(Part.read(str(STEP/(name+'.step')))))
print('Opened',rep,flush=True)
assert rep['card']==rep['assembly_card']
assert rep['step']['solids']==rep['card']['solids']==sum(len(o.Shape.Solids) for o in gpu)
assert abs(rep['step']['sum_volume']-rep['card']['sum_volume'])<.01
assert rep['card']['bounds']==rep['step']['bounds']==[-4,1,43.5,126,51,355.5]
frame=e.Chassis.Group
lead=e.Adapters.Group
assert len(frame)==18 and len(lead)==len(zs) and len(e.Probes.Group)==9
for doc in (d,e):
    check_shroud(doc)
    for attr,value in RX.items():
        if attr in ('Outboard','RearOverhang'):continue
        assert abs(getattr(doc.RX,attr).Value-value)<1e-5,attr
    sockets=[o for o in parts(doc) if o.Name.startswith('PowerSocket')]
    assert len(sockets)==len(zs)
    for o,z in zip(sockets,zs):
        bb=o.Shape.BoundBox
        assert abs(bb.Center.z-43.5-z)<1e-5 and abs(bb.XMin+4)<1e-5 and abs(bb.Center.y-40.4)<1e-5
for o,z in zip(lead,zs):
    assert o.Shape.isValid() and o.Shape.Volume>0 and len(o.Shape.Solids)==1
    bb=o.Shape.BoundBox
    assert abs(bb.Center.z-43.5-z)<1e-5 and abs(bb.XMin+12)<1e-5 and abs(bb.YMax-65.5)<1e-5
rep['adapters']=[bounds(o.Shape) for o in lead]
# Narrow phase on individual solids. The AABB is only used to rule out separated pairs.
cache={o.Name:[(s,s.BoundBox) for s in o.Shape.Solids] for o in gpu+frame+lead}
def check(key,pairs):
    pos=[]
    count=0
    for a,b in pairs:
        count+=1
        if not collide(a.Shape.BoundBox,b.Shape.BoundBox):continue
        for s,bb1 in cache[a.Name]:
            for t,bb2 in cache[b.Name]:
                if not collide(bb1,bb2):continue
                common=s.common(t)
                if common.Volume>1e-5:
                    pos.append(dict(parts=[a.Name,b.Name],volume=round(common.Volume,6),bounds=bounds(common)))
    rep[key]=dict(object_pairs=count,overlaps=pos)
    print(key,count,pos[:8],flush=True)
check('gpu_components',combinations(gpu,2))
check('adjacent_adapters',combinations(lead,2))
check('adapter_case',product(lead,frame))
check('adapter_gpu',product(lead,gpu))
check('gpu_case',product(gpu,frame))

# Gauge solids are external to the card. No thread size or engagement depth is inferred.
rep['probe_diameter']=3
rep['gauge_vs_plate']=[]
for i,o in enumerate(e.Probes.Group):
    plate=e.Frame02 if i<6 else e.Frame16
    p=o.Shape.BoundBox.Center
    v=o.Shape.common(plate.Shape).Volume
    rep['gauge_vs_plate'].append(dict(gauge=i+1,plate=plate.Name,x=round(p.x,3),y=round(p.y,3),
        overlap=round(v,5),clear=v<1e-5))
# Extrude actual connector silhouettes through the entire 3.5 mm panel.
rep['video_vs_plate']=[]
for o in [o for o in gpu if o.Name.startswith('Video')]:
    f=max([f for f in o.Shape.Faces if abs(f.BoundBox.ZMin-43.5)<1e-5 and f.BoundBox.ZLength<1e-5],key=lambda f:f.Area)
    tool=Part.Face(f.OuterWire).extrude(A.Vector(0,0,-3.5))
    v=tool.common(e.Frame02.Shape).Volume
    rep['video_vs_plate'].append(dict(name=o.Label,volume=round(v,5)))
print('Probes',rep['gauge_vs_plate'],rep['video_vs_plate'],flush=True)
rep['margins']={k:round(getattr(e.RX,k).Value,4) for k in
    ['TailClearance','TailToSlot','OuterAToSlot','OuterBToSlot','NearMargin','FarMargin','PlugGap']}
for doc in [d,e]:
    doc.RX.CardLength=313
    doc.RX.FirstSocket=186
    doc.RX.TopRowY=39.5
    doc.RX.OutsideA=38
    doc.RX.OutsideB=80.5
    doc.RX.PlugWidth=19
    if xt: doc.RX.XTNear=166
    parts(doc)
    assert abs(doc.Card.Shape.BoundBox.ZMax-356.5)<1e-5
    target=209.5 if xt else 229.5
    assert abs(doc.PowerSocket.Shape.BoundBox.Center.z-target)<1e-5
    assert abs(doc.TailBoss.Shape.BoundBox.Center.y-39.5)<1e-5
    assert abs(doc.RX.TailClearance.Value-.5)<1e-5
    for panel,posts in [(doc.PortGrille,[doc.IOStand004,doc.IOStand005]),
                        (doc.TailGrille,[doc.TailBoss,doc.TailBoss001,doc.TailBoss002])]:
        assert all(panel.Shape.common(post.Shape).Volume<1e-5 for post in posts)
    if doc==e:
        assert abs(e.Lead.Shape.BoundBox.Center.z-target)<1e-5
        assert abs(e.Lead.Shape.BoundBox.ZLength-19)<1e-5
        # Moving the hole pattern back to the previous revision must fail on five slots.
        assert [i for i,o in enumerate(e.Probes.Group) if
            o.Shape.common((e.Frame02 if i<6 else e.Frame16).Shape).Volume>1e-5]==[4,5,6,7,8]
rep['adapter_case']['compatible']=not rep['adapter_case']['overlaps']
rep['shroud_test']='PASS: closed end panels, open I/O bay, both bevels and editable boss clearances'
rep['pcie_skirt_test']='PASS: solid web, four full-length ribs, two open windows and three supports'
rep['edit_test']='PASS in both FCStd files; changes discarded'
CHECKS.mkdir(parents=True,exist_ok=True)
(CHECKS/('checks_XT.json' if xt else 'checks.json')).write_text(json.dumps(rep,ensure_ascii=False,indent=2)+'\n')
assert all(row['clear'] for row in rep['gauge_vs_plate'])
assert all(row['volume']<1e-5 for row in rep['video_vs_plate'])
# The unsupported third lead crosses both restored shell lips. Require these
# exact hit pairs on XT and an entirely clear two-plug assembly on RX 9070.
hits=rep['adapter_case']['overlaps']
assert sorted(row['parts'] for row in hits)==([['Lead','Frame08'],['Lead','Frame09']] if xt else []),hits
assert rep['margins']['NearMargin']==(-18 if xt else 2) and rep['margins']['FarMargin']==2
for k in ('gpu_case','adapter_gpu','adjacent_adapters','gpu_components'):
    assert not rep[k]['overlaps'],(k,rep[k]['overlaps'])
print('PASS: expected third-lead interference' if xt else 'PASS',model,flush=True)
