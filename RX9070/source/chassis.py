"""Build the common case from its native features and measured card dimensions."""
import FreeCAD as A, FreeCADGui as G, Part, Sketcher, PartDesign, MeshPart, Import
from pathlib import Path
import sys, os, traceback
sys.path.insert(0,str(Path(__file__).resolve().parent))
from measurements import COMMON, RX, XT_NEAR, PLUG_WIDTH

from ff04_paths import CAD
import case_features, fit_hardware
V=A.Vector

def dims(o,k,v):
    if isinstance(v,str):
        o.setExpression(k,v)
    else:
        setattr(o,k,v)

def block(name,label,xyz,size):
    o=d.addObject('Part::Box',name)
    o.Label=label
    o.Placement=A.Placement(V(*(0 if isinstance(v,str) else v for v in xyz)),A.Rotation())
    for k,v in zip('xyz',xyz):
        if isinstance(v,str): o.setExpression('Placement.Base.'+k,v)
    for k,v in zip(('Length','Width','Height'),size): dims(o,k,v)
    o.Visibility=False
    return o

def combined(base,extra):
    tool=d.addObject('Part::MultiFuse','SteppedOpening')
    tool.Label='阶梯让位 · 保护固定孔与榫头'
    tool.Shapes=[base,extra]
    tool.Refine=True
    tool.Visibility=False
    return tool

def settings():
    f.Label='00   |   PRIME RX 9070    ·    双 8-pin Fit  [mm]'
    for k in ('FirstSocket','SecondSocket','SocketY','OutsideA','OutsideB','OutsideY','InnerY','TopRowY','CardLength'):
        setattr(f,k,RX[k])
    for k,v,tip in [
        ('XTNear',XT_NEAR,'仅作试尺近端参考刻口，XT 暂停支持'),
        ('Outboard',RX['Outboard'],'180° 弯头超出供电侧外罩 W 的距离'),
        ('RearOverhang',RX['RearOverhang'],'180° 弯头超出背板 B 的距离'),
        ('TabX',15.65,'下中梁近端台阶 X，保护 X=20.15 的主板孔'),
        ('TabZ',201.6,'下中梁宽槽起点，保护 Z=197.1 的主板孔')]:
        f.addProperty('App::PropertyLength',k,'07 PRIME  窗口与弯头',tip)
        setattr(f,k,v)
    f.PlugWidth=PLUG_WIDTH
    f.setExpression('ReturnY','51 mm + RearOverhang + EndMargin')
    f.setEditorMode('ReturnY',1)
    for i,x in enumerate([RX['TailX']+j*RX['TailPitch'] for j in range(3)]):
        sk=d.getObject('TailSlot'+suffix(i)).Base
        p=sk.Placement
        p.Base=V(x,p.Base.y,p.Base.z)
        sk.Placement=p
    for i in range(4):
        sk=d.getObject('InnerSlot'+suffix(i)).Base
        p=sk.Placement
        p.Base=V(RX['InnerX'+str(i+1)],p.Base.y,p.Base.z)
        sk.Placement=p

def suffix(j):
    return '%03d'%j if j else ''

def cuts():
    # The motherboard hole at (20.15,197.10) is not expendable.
    win=d.SpineLowerWindow
    win.setExpression('Placement.Base.z','Fit.TabZ')
    win.setExpression('Height','Fit.SpineEndZ + 3 mm - Fit.TabZ')
    lip=block('SpineToe','下中梁 · 近端窄槽',('Fit.LeftX - 2 mm',23,'Fit.SpineStartZ'),
              ('Fit.TabX - Fit.LeftX + 2 mm','max(73 mm; Fit.ReturnY) - 23 mm','Fit.TabZ + 1 mm - Fit.SpineStartZ'))
    d.LowerReturn.Tool=combined(win,lip)
    tick=block('XTTick','近端刻口 · 干涉核对用',(-1,4,'Fit.XTNear - 0.4 mm'),(5,5,.8))
    d.TestGaugeTools.Links=d.TestGaugeTools.Links+[tick]
    d.TestGauge.Label='T1  双 8-pin · 使用离挡边较远的两个刻口'

def leads():
    for i in range(2):
        p,t,u=[d.getObject(n+suffix(i)) for n in ('MatingPlug','Turn','Lead')]
        p.setExpression('Length','Fit.Outboard')
        p.setExpression('Placement.Base.x','Fit.EdgeX - Fit.Outboard')
        t.setExpression('Placement.Base.x','Fit.EdgeX - Fit.Outboard')
        t.setExpression('Length','Fit.Outboard - 3 mm')
        t.setExpression('Width','51 mm + Fit.RearOverhang - Fit.SocketY - 8 mm')
        u.setExpression('Width','Fit.RearOverhang - 1 mm')

def run():
    global d,f
    CAD.mkdir(exist_ok=True,parents=True)
    G.showMainWindow()
    d=case_features.make(COMMON)
    f=d.Fit
    settings()
    cuts()
    leads()
    print('Recomputing',flush=True)
    d.recompute()
    bad=[(o.Name,o.getStatusString()) for o in d.Objects if 'Invalid' in o.State]
    assert not bad,bad
    parts={o.PartID:o for o in d.Objects if 'PartID' in o.PropertiesList}
    assert len(parts)==25
    for k,o in parts.items():
        s=o.Shape
        assert s.isValid() and len(s.Solids)==1 and s.Solids[0].isClosed() and s.Volume>0,k
        print(k,s.BoundBox,flush=True)
    for o in d.Objects:
        if o.isDerivedFrom('Part::Feature'):o.Visibility=getattr(o,'BuildSet','')=='Main'
    d.Reference.Visibility=False
    d.Gauges.Visibility=False
    fit_hardware.add_references(d)
    d.recompute()
    print('window',f.StartZ,f.EndZ,f.Span,flush=True)
    G.activeDocument().activeView().fitAll()
    d.saveAs(str(CAD/(COMMON+'.FCStd')))
    print('Saved',flush=True)

if __name__=='__main__':
    try:
        run()
    except BaseException:
        traceback.print_exc()
        os._exit(1)
    os._exit(0)
