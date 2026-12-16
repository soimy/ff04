"""Self-contained, non-printing fit references in FF04 coordinates (mm)."""
import math
import FreeCAD as A
import Part
import build as gpu
from build import V, X, Y, Z, box, bundle, cut, cyl, group, paint, panel, plate, ring
from case_features import ITX_HOLES

graphite, black, silver, copper = '343e49', '161d26', 'b5c1cb', 'd28a4d'
pcb, trim, blade = '165658', '718899', '556476'
PCB_Y = 58 + 6
FRONT = PCB_Y + 1.6
SFX_ORIGIN = (170, 134.5, 219)  # local (0,0,0) after a half turn about Z
SFX_SIZE = (100, 63.5, 125)


def feature(parent, name, label, shape, color):
    obj = parent.newObject('Part::Feature', name)
    obj.Label = label
    obj.Shape = shape
    paint(obj, color)
    return obj


def card(parent):
    # Use the same generator as the standalone card, but freeze only the finished
    # solids. No tools, manufacturer bracket or path to a second FCStd is needed.
    assert not gpu.XT
    doc = gpu.create()
    try:
        for src in doc.Card.Group:
            dest = group(parent, 'GPU' + src.Name, src.Label)
            for part in src.Group:
                if part in gpu.physical:
                    obj = feature(dest, 'GPU' + part.Name, part.Label, part.Shape.copy(), gpu.shell)
                    obj.ViewObject.ShapeColor = part.ViewObject.ShapeColor
        assert sum(len(g.Group) for g in parent.Group) == len(gpu.physical)
    finally:
        A.closeDocument(doc.Name)
        A.setActiveDocument(parent.Document.Name)


def rotor(parent, key, x, y, z, radius, depth):
    # Curved, swept blades in the XZ plane. The air intake side is identified
    # by the exposed rotor, with the struts on the exhaust side.
    hub = radius * .32
    vanes = []
    for i in range(9):
        outline = []
        for t, angle in [(0,-6),(.35,-4),(.7,3),(1,15),(1,33),(.74,24),(.4,17),(0,15)]:
            r = hub + .1 + t * (radius - hub - .1)
            a = math.radians(40*i + angle)
            outline.append((x+r*math.cos(a), z+r*math.sin(a)))
        vanes.append(panel(outline, y+.25, depth-.5))
    feature(parent, key+'Blades', '九叶风扇', bundle(vanes), blade)
    feature(parent, key+'Hub', '风扇轮毂', cyl(x,y,z,hub,depth,Y), black)


def power(parent):
    # Fan faces the outer shell, AC stays on the side of the three clips.
    parent.Placement = A.Placement(V(*SFX_ORIGIN), A.Rotation(Z,180))
    body = box(0,0,0,*SFX_SIZE)
    openings = [cyl(50,-1,62.5,46,8,Y)]
    for x in (9,91):
        for z in (21.5,103.5):
            openings.append(cyl(x,-1,z,2.1,2,Y))
    # Recessed IEC C14, switch and exhaust grille. All fit within the PSU envelope.
    inlet = [(15,91),(43,91),(43,104),(38,110),(20,110),(15,104)]
    cavity = panel(inlet, -.1, 10.1, X)
    switch = box(0,47,90,3,11,21)
    openings += [box(-1,12,88,11,34,25), switch]
    openings += [box(-1,9,10+6*i,3,46,3) for i in range(12)]
    feature(parent, 'ACBezel', '交流输入 · IEC C14 朝 +X',
            box(0,12,88,10,34,25).cut(cavity), black)
    pins = [box(2,y,z,8,6,1.6) for y,z in [(19,95),(33,95),(26,104)]]
    feature(parent, 'ACContacts', '交流口 · 三片插脚', bundle(pins), silver)
    feature(parent, 'ACSwitch', '电源开关', switch, 'b95735')
    # Representative 18+10, four 8-pin and two peripheral sockets. These
    # openings describe the mating face, not a pinout or a cable bend radius.
    sockets = []
    for y, rows in [(11,[(10,9),(55,5),(84,4)]),
                    (29,[(10,4),(34,4),(58,4)]),(47,[(10,3),(30,3)])]:
        for z,n in rows:
            shell = box(92,y,z,8,11,n*4.2+2)
            openings.append(shell)
            holes = [box(94,y+1.9+j*4.2,z+1.6+i*4.2,7,3,3)
                     for i in range(n) for j in range(2)]
            sockets.append(cut(shell, *holes))
    feature(parent, 'ModularSockets', '模组接口朝 −X · 排布示意', bundle(sockets), black)
    feature(parent, 'PowerUnit', '标准 SFX · 125 × 100 × 63.5', cut(body,*openings), graphite)
    rotor(parent, 'Power', 50,1.5,62.5,45,5)
    rings = [ring(50,0,62.5,r,r-1,1,Y) for r in (16,23,30,37,44)]
    feature(parent, 'PowerGuard', 'Ø92 进风面朝外壳（+Y）', bundle(rings), silver)
    feature(parent, 'PowerSpokes', '风扇护网支撑', bundle([
        box(49,1,16.6,2,.5,91.8), box(4.1,1,61.5,44.9,.5,2), box(51,1,61.5,44.9,.5,2)]), trim)


def plug_space(parent):
    # Project each actual mating face by 22 mm. Keep these plug gauges
    # separate from both the bare SFX body and the two GPU adapters.
    blocks=[]
    for socket in parent.Document.ModularSockets.Shape.Solids:
        shape=socket.copy()
        shape.Placement=parent.Document.SFX.Placement.multiply(socket.Placement)
        b=shape.BoundBox
        blocks.append(box(b.XMin-22,b.YMin,b.ZMin,22,b.YLength,b.ZLength))
    mod=feature(parent,'ModularSpace','模组插头 · 全部插满的占位',bundle(blocks),'ce773c')
    ac=feature(parent,'C13Space','交流弯头 · 朝中梁出线',box(170,90,308,22,31,22),'c1673a')
    for o in (mod,ac):
        o.ViewObject.Transparency=35


def motherboard(parent):
    # Same four through axes as SpineBaseSketch. The rear I/O edge faces -Z.
    board = box(13.8,PCB_Y,37.26,170,1.6,170)
    bores = [cyl(x,PCB_Y-1,z,1.6,4,Y) for x,z in ITX_HOLES]
    feature(parent, 'ITXPCB', 'Mini-ITX · 170 × 170 × 1.6', cut(board,*bores), pcb)
    feature(parent, 'ITXPosts', '主板铜柱 · 6 mm',
            bundle(ring(x,58,z,2.65,1.4,6) for x,z in ITX_HOLES), copper)
    feature(parent, 'ITXPads', '固定孔焊盘',
            bundle(ring(x,FRONT,z,3.3,1.6,.1) for x,z in ITX_HOLES), copper)
    feature(parent, 'RearIO', '后置 I/O 朝底座（−Z）', bundle(
        box(x,FRONT,33,w,h,20) for x,w,h in [(31,19,24),(52,17,31),(71,25,21),
                                              (98,17,28),(117,22,32),(141,24,31)]), silver)
    feature(parent, 'IOInserts', '后置接口示意', bundle(
        box(x,FRONT+4,32.8,13,6,.2) for x in (34,54,76,100,121,146)), black)
    feature(parent, 'ITXPCIe', 'PCIe ×16 · 转接线插槽',
            box(20,FRONT,66,10,11,90).cut(box(24,FRONT+4,68,2,8,86)), black)
    feature(parent, 'DimmSlots', '内存插槽', bundle(box(32,FRONT,z,140,7,6)
                                                      for z in (174,182)), black)
    feature(parent, 'Dimms', '内存 × 2 · 自板面高 34 mm',
            bundle(box(35,FRONT+7,z,133,27,4) for z in (175,183)), trim)
    feature(parent, 'ITXHeaders', '主板 24-pin 与 CPU 8-pin · 位置示意',
            bundle([box(91,FRONT,192,52,13,11), box(167,FRONT,86,11,13,18)]), black)
    feature(parent, 'ITXVRM', '供电散热片 · 估算', bundle(
        box(164,FRONT,110+6*i,14,24,4.5) for i in range(10)), trim)
    socket = feature(parent, 'CpuSocket', '插座与 CPU 顶面 · 高 8 mm',
                     box(0,0,0,48,8,48), silver)
    socket.Placement = A.Placement(V(0,FRONT,0), A.Rotation())
    socket.setExpression('Placement.Base.x', 'Fit.CpuX - 24 mm')
    socket.setExpression('Placement.Base.z', 'Fit.CpuZ - 24 mm')


def cooler(parent):
    # Origin at the centre of the CPU lid. Change the fin depth to adjust
    # total height, keeping the 15 mm fan and contact surface intact.
    parent.Placement = A.Placement(V(0,FRONT+8,0), A.Rotation())
    parent.setExpression('Placement.Base.x', 'Fit.CpuX')
    parent.setExpression('Placement.Base.z', 'Fit.CpuZ')
    feature(parent, 'CpuBase', '下压式散热器 · 接触底座', box(-23,0,-23,46,14,46), silver)
    feature(parent, 'Heatpipes', '六根 Ø6 热管 · 走向示意',
            bundle(cyl(-56,17,z,3,112,X) for z in (-18,-11,-4,4,11,18)), copper)
    fins = []
    for i in range(39):
        x = -57.6 + 3*i
        corners = [V(x+dx,20,z) for dx,z in [(0,-58),(1.2,-58),(1.2,58),(0,58),(0,-58)]]
        fins.append(Part.Face(Part.makePolygon(corners)))
    section = feature(parent, 'FinSection', '鳍片截面', bundle(fins), silver)
    sink = parent.newObject('Part::Extrusion', 'CpuFins')
    sink.Label = '下压鳍片 · 高度随 Fit.CoolerHeight 联动'
    sink.Base = section
    sink.DirMode = 'Custom'
    sink.Dir = Y
    sink.Solid = True
    sink.setExpression('LengthFwd','Fit.CoolerHeight - 35 mm')
    paint(sink, silver)
    section.Visibility = False
    fan = group(parent, 'CpuFan', '120 × 15 风扇 · 由 +Y 吹向主板（−Y）')
    fan.setExpression('Placement.Base.y', 'Fit.CoolerHeight - 15 mm')
    holes = [cyl(x,-1,z,2.25,17,Y) for x in (-52.5,52.5) for z in (-52.5,52.5)]
    frame = cut(plate(-60,0,-60,120,15,120,6),cyl(0,-1,0,57.5,17,Y),*holes)
    feature(fan, 'CpuFanFrame', '风扇框 · 120 × 120', frame, graphite)
    cross = box(-57.5,0,-2,115,2,4).fuse(box(-2,0,-57.5,4,2,115))
    feature(fan, 'CpuFanStruts', '电机支撑', cross.common(cyl(0,0,0,57.5,2,Y)), black)
    rotor(fan, 'CpuFan', 0,2,0,56,12.8)


def add_references(doc):
    for name,value,tip in [('CpuX',100,'CPU 中心 X，按实际主板调整'),
                           ('CpuZ',115,'CPU 中心 Z，按实际主板调整'),
                           ('CoolerHeight',67,'含 15 mm 风扇，自 CPU 顶面量起，须大于 35 mm')]:
        doc.Fit.addProperty('App::PropertyLength',name,'08 ITX  散热器',tip)
        setattr(doc.Fit,name,value)
    for key,label,build in [
            ('GPU9070','08  |  RX 9070 · 双 8-pin · 拆挡板模型快照',card),
            ('SFX','09  |  SFX · 外侧进风 +Y / 模组 −X / 交流 +X',power),
            ('ITX','10  |  Mini-ITX · 主板与内存示意',motherboard),
            ('CpuCooler','11  |  CPU 下压散热器 · 120 × 120 · 高度可调',cooler),
            ('PlugSpace','12  |  SFX 插头占位 · 估算伸出 22 mm',plug_space)]:
        part = doc.addObject('App::Part', key)
        part.Label = label
        build(part)
        doc.recompute()
        part.Visibility = False
        print(key,part.Shape.BoundBox,flush=True)
    assert not [o.Name for o in doc.Objects if 'Invalid' in o.State]
