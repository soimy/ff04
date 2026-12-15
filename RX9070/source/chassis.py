"""Build the common case from its native features and measured card dimensions."""
import FreeCAD as A, FreeCADGui as G, Part, Sketcher, PartDesign, MeshPart, Import
from pathlib import Path
import sys, os, traceback
sys.path.insert(0,str(Path(__file__).resolve().parent))
from measurements import COMMON, RX, XT_NEAR, PLUG_WIDTH

from ff04_paths import CAD
import case_features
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
    f.Label='00   |   PRIME 9070 + XT    ·    共用机壳 Fit  [mm]'
    for k in ('FirstSocket','SecondSocket','SocketY','OutsideA','OutsideB','OutsideY','InnerY','TopRowY','CardLength'):
        setattr(f,k,RX[k])
    for k,v,tip in [
        ('XTNear',XT_NEAR,'仅 XT 多出的插座，距挡板内面，按照片推算'),
        ('Outboard',RX['Outboard'],'180° 弯头超出供电侧外罩 W 的距离'),
        ('RearOverhang',RX['RearOverhang'],'180° 弯头超出背板 B 的距离'),
        ('SeamY',66.5,'上下壳接缝处缺口终点，保留 Y=67 的定位榫'),
        ('TabX',15.65,'下中梁近端台阶 X，保护 X=20.15 的主板孔'),
        ('TabZ',201.6,'下中梁宽槽起点，保护 Z=197.1 的主板孔')]:
        f.addProperty('App::PropertyLength',k,'07 PRIME  兼容两款',tip)
        setattr(f,k,v)
    f.PlugWidth=PLUG_WIDTH
    f.setExpression('StartZ','PortPlane + XTNear - PlugWidth / 2 - EndMargin')
    # Keep 3 mm of metal/plastic at the seam screw and open into the existing tie slot
    # at the upper end, instead of leaving a thin bridge to the next cutout.
    f.ReturnY=73
    f.setExpression('EndZ','max(271 mm; PortPlane + SecondSocket + PlugWidth / 2 + EndMargin)')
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
    # At the joint only open up to Y=66.5. Both versions retain the registration tooth.
    for tail in ('','001'):
        lower=d.getObject('BottomHoles'+tail)
        upper=d.getObject('TwinSocketNotch'+tail)
        low=block('SeamLow','下壳 · 三插座让位',('Fit.LeftX - 2 mm',23,'Fit.StartZ'),
                  ('19 mm - Fit.LeftX','Fit.SeamY - 23 mm','216 mm - Fit.StartZ'))
        lower.Tool.Links=lower.Tool.Links+[low]
        high=block('SeamHigh','上壳 · 接缝处窄槽',('Fit.LeftX - 2 mm',23,'Fit.StartZ'),
                   ('19 mm - Fit.LeftX','Fit.SeamY - 23 mm','216 mm - Fit.StartZ'))
        wide=upper.Tool
        wide.Label='2 / 3 × 8-pin · 上壳让位'
        wide.setExpression('Placement.Base.z','215 mm')
        wide.setExpression('Height','Fit.EndZ - 215 mm')
        upper.Tool=combined(wide,high)
    # The motherboard hole at (20.15,197.10) is not expendable.
    win=d.SpineLowerWindow
    win.setExpression('Placement.Base.z','Fit.TabZ')
    win.setExpression('Height','Fit.EndZ + 3 mm - Fit.TabZ')
    lip=block('SpineToe','XT · 下中梁窄槽',('Fit.LeftX - 2 mm',23,'Fit.StartZ'),
              ('Fit.TabX - Fit.LeftX + 2 mm','Fit.ReturnY - 23 mm','Fit.TabZ + 1 mm - Fit.StartZ'))
    d.LowerReturn.Tool=combined(win,lip)
    tick=block('XTTick','XT · 靠接口端的插座标记',(-1,4,'Fit.XTNear - 0.4 mm'),(5,5,.8))
    d.TestGaugeTools.Links=d.TestGaugeTools.Links+[tick]
    d.TestGauge.Label='T1   2 / 3 × 8-pin · 最靠挡边的刻口仅 XT 使用'

def leads():
    # Approximate adapter profile and a routing corridor. The XT-only return
    # must clear the step in the lower spine, so the wire runs behind Y=58.
    for i,key in enumerate(['FirstSocket','SecondSocket','XTNear']):
        z='Fit.PortPlane + Fit.'+key+' - Fit.PlugWidth / 2'
        if i<2:
            p,t,u=[d.getObject(n+suffix(i)) for n in ('MatingPlug','Turn','Lead')]
            p.setExpression('Length','Fit.Outboard')
            p.setExpression('Placement.Base.x','Fit.EdgeX - Fit.Outboard')
            t.setExpression('Placement.Base.x','Fit.EdgeX - Fit.Outboard')
            t.setExpression('Length','Fit.Outboard - 3 mm')
            t.setExpression('Width','51 mm + Fit.RearOverhang - Fit.SocketY - 8 mm')
            u.setExpression('Width','Fit.RearOverhang - 1 mm')
        else:
            p=block('XTPlug','XT 额外插头',('Fit.EdgeX - Fit.Outboard','Fit.SocketY - 8 mm',z),
                    ('Fit.Outboard',16,'Fit.PlugWidth'))
            t=block('XTBend','XT 回折',('Fit.EdgeX - Fit.Outboard','Fit.SocketY + 8 mm',z),
                    ('Fit.Outboard - 3 mm','51 mm + Fit.RearOverhang - Fit.SocketY - 8 mm','Fit.PlugWidth'))
            u=block('XTLead','XT 弯头后段',('Fit.EdgeX - 3 mm',52,z),
                    ('Fit.TabX - Fit.EdgeX + 2 mm','Fit.RearOverhang - 1 mm','Fit.PlugWidth'))
            wire=block('XTRoute','XT 线束 · 仅示意',('Fit.TabX - 1 mm',59,z),
                    ('56 mm - Fit.TabX','Fit.RearOverhang - 8 mm','Fit.PlugWidth'))
            third=d.addObject('Part::MultiFuse','XTEnvelope')
            third.Label='XT 专用 · 额外 8-pin 与线束通道假设'
            third.Shapes=[p,t,u,wire]
            third.Refine=True
            d.Reference.addObject(third)
            third.ViewObject.ShapeColor=(.9,.42,.09)
            third.ViewObject.Transparency=18
            third.Visibility=False
    d.Fingers.setExpression('Placement.Base.z','Fit.PortPlane + 46 mm')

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
    d.recompute()
    print('window',f.StartZ,f.EndZ,f.Span,flush=True)
    G.activeDocument().activeView().fitAll()
    d.saveAs(str(CAD/(COMMON+'.FCStd')))
    print('Saved',flush=True)

if __name__=='__main__':
    try:run()
    except BaseException:
        traceback.print_exc()
        os._exit(1)
    os._exit(0)
