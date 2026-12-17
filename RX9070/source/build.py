"""ASUS PRIME RX9070 O16G • independent FreeCAD GUI process, millimetres.
X runs from power to PCIe, Y from fans to back, local Z from the I/O seat to tail.
Set RX_OUTPUT to build in a scratch directory. No external proxy is used on reopen.
"""
import FreeCAD as A
import FreeCADGui as G
import Part as P
import Import, Sketcher, PartDesign
from pathlib import Path
import math as m, os, traceback, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from measurements import COMMON, RX, XT_NEAR, PLUG_WIDTH, WINDOW_LOW, WINDOW_HIGH

from ff04_paths import CAD, STEP
CASE = CAD / (COMMON+'.FCStd')
XT = '--xt' in sys.argv
MODEL = 'RX9070XT' if XT else 'RX9070'
NAME = 'PRIME_'+MODEL+'_O16G'
SOCKETS = (['XTNear'] if XT else [])+['FirstSocket','SecondSocket']
V = A.Vector
X, Y, Z = V(1,0,0), V(0,1,0), V(0,0,1)
black='191e26'
shell='303642'
gun='434b57'
accent='b5bcc4'
metal='929da6'
alu='717b86'
dark='232832'
pcb='182127'
gold='d9a359'
rubber='10141b'
face='RX.SeatZ'
body='RX.SeatZ + RX.CardLength - 312 mm'

def rgb(s):
    return tuple(int(s[i:i+2],16)/255 for i in [0,2,4])

def box(x,y,z,a,b,c):
    return P.makeBox(a,b,c,V(x,y,z))

def cyl(x,y,z,r,h,axis=Z):
    return P.makeCylinder(r,h,V(x,y,z),axis)

def bundle(parts):
    return P.makeCompound(list(parts))

def cut(s,*tools):
    return s.cut(list(tools))

def fil(s,r,axis,pred=lambda p:True):
    edges=[e for e in s.Edges if isinstance(e.Curve,P.Line)
           and abs(e.tangentAt(0).dot(axis))>.9999 and pred(e.CenterOfMass)]
    return s.makeFillet(r,edges)

def plate(x,y,z,w,h,l,r):
    return fil(box(x,y,z,w,h,l),r,Y)

def panel(points,level,thickness,axis=Y):
    # XZ in the front view, XY at the two ends, YZ on the power side.
    def pt(a,b):
        return V(a,level,b) if axis==Y else (V(a,b,level) if axis==Z else V(level,a,b))
    poly=[pt(*p) for p in points]
    return P.Face(P.makePolygon(poly+[poly[0]])).extrude(axis*thickness)

def ring(x,y,z,r,ri,h,axis=Y):
    return cyl(x,y,z,r,h,axis).cut(cyl(x,y,z,ri,h,axis))

def paint(o,c,mode='Shaded'):
    view=o.ViewObject
    view.DisplayMode=mode
    view.ShapeColor=rgb(c)
    view.LineColor=rgb('151922')
    view.LineWidth=1.
    view.Deviation=.16
    view.AngularDeflection=7.

def add(group,key,label,s,c,x=0,y=0,z=body):
    ob=group.newObject('Part::Feature',key)
    ob.Label=label
    # Preserve OCCT's intrinsic location independently from the editable placement.
    if not s.Placement.isIdentity():
        s=bundle([s])
    ob.Shape=s
    ob.Placement=A.Placement(V(*[0 if isinstance(v,str) else v for v in (x,y,z)]),A.Rotation())
    for axis,v in zip('xyz',(x,y,z)):
        if isinstance(v,str):
            ob.setExpression('Placement.Base.'+axis,v)
    paint(ob,c)
    if group in assembly:
        physical.append(ob)
    return ob

def group(parent,key,label):
    g=parent.newObject('App::Part',key)
    g.Label=label
    return g

def controls():
    def dims(title,rows):
        for name,value,tip in rows:
            k='Distance' if name=='SocketX' else 'Length'
            rx.addProperty('App::Property'+k,name,title,tip)
            setattr(rx,name,float(value))
    dims('01  安装基准  |  mm',[
        ('SeatZ',RX['SeatZ'],'FF04 的 02 号端板贴合面，显卡沿 +Z 安装'),
        ('CardLength',RX['CardLength'],'挡板内贴合面到卡尾最远点。小量修正改变头部缩进，散热组件整体随卡尾移动'),
        ('PcieStart',RX['PcieStart'],'贴合面至第一段金手指起点，沿 +Z'),
        ('PcieMidY',46.6,'PCB 厚度中面 Y。调整时同时复查插座、视频口和背板')])
    dims('02  供电  |  8-pin',([('XTNear',XT_NEAR,'XT 额外插座 · 由官方图和实测间距推算')] if XT else [])+[
        ('FirstSocket',RX['FirstSocket'],'I/O 端到 P1 中心，XT 对应中间插座'),
        ('SecondSocket',RX['SecondSocket'],'贴合面至靠卡尾的 P2 中心'),
        ('SocketY',RX['SocketY'],'插座中心 Y = 51 − 背板外平面至中心距离'),
        ('SocketX',RX['SocketX'],'插座开口端面 X = −4 + 相对供电侧最外沿内缩量'),
        ('PlugWidth',PLUG_WIDTH,'沿 Z 的单只转接头宽度，未实测')])
    dims('03  I/O  |  从供电侧起算',[
        ('PortY',RX['PortY'],'四个视频接口中心的机箱 Y'),
        ('InnerY',RX['InnerY'],'内排四孔 Y，靠近视频接口'),
        ('OutsideY',RX['OutsideY'],'外排两孔 Y，靠近风扇'),
        ('OutsideA',RX['OutsideA'],'外排第一孔 X'),
        ('OutsideB',RX['OutsideB'],'外排第二孔 X'),
        ('PortProjection',0,'金属接口前脸相对挡板贴合面向外突出量，沿 −Z')]+
        [('PortX'+str(i),RX['InnerX'+str(i)],'视频口中心 X，按内排孔中心估算') for i in range(1,5)]+
        [('InnerX'+str(i),RX['InnerX'+str(i)],'内排孔中心 X') for i in range(1,5)])
    dims('04  卡尾  |  三孔',[
        ('TopRowY',RX['TopRowY'],'孔排 Y = 51 − 背板外平面至孔心距离'),
        ('TailX',RX['TailX'],'供电侧第一孔 X = −4 + 从供电侧最外沿到孔心的距离'),
        ('TailPitch',RX['TailPitch'],'相邻孔中心距，三孔按等距处理'),
        ('TailRecess',0,'从卡尾最远点到孔口承压面的内缩量')])
    rx.addProperty('App::PropertyString','Basis','05  说明')
    rx.Basis=('XT · 三插座推算，安装孔沿用 9070，待实测' if XT else 'RX 9070 · 按实测单校正')+' · 不含原挡板'
    rx.setEditorMode('Basis',1)
    for key,formula,tip in [
        ('TailClearance','357 mm - SeatZ - CardLength','卡尾最远点至共用顶框下表面净距'),
        ('TailToSlot','TopRowY - 40.5 mm','卡尾孔排相对共用顶框长孔的横向偏差'),
        ('OuterAToSlot','OutsideA - 39 mm','接口外排第一孔相对端板长孔横向偏差'),
        ('OuterBToSlot','OutsideB - 81 mm','接口外排第二孔相对端板长孔横向偏差'),
        ('NearMargin','SeatZ + '+SOCKETS[0]+f' - PlugWidth / 2 - {WINDOW_LOW:g} mm','插头至共用侧窗近端的距离'),
        ('FarMargin',f'{WINDOW_HIGH:g} mm - SeatZ - SecondSocket - PlugWidth / 2','插头至共用侧窗远端的距离'),
        ('PlugGap','SecondSocket - FirstSocket - PlugWidth','P1、P2 插头之间的净距')]:
        rx.addProperty('App::PropertyDistance',key,'06  共用 FF04  |  偏差与余量',tip)
        rx.setExpression(key,formula)
        rx.setEditorMode(key,1)

# IMG_1438 / IMG_1439: shallow moulded ribs with a continuous wall behind them.
# Measured seats and hole centres are independent of these cosmetic estimates.
BEVEL=1.8
END_WALL=2.6
RELIEF=1.2
RIB_Y=[7.5+4.25*i for i in range(10)]
RIB_HEIGHT=1.55

def rolled(inset):
    # All offsets share the centre (10, 15.2), including the recessed end faces.
    blank=box(-4+inset,1.2+inset,3.2,116.5-inset,47.9-inset,308.8)
    return fil(blank,14-inset,Z,lambda p:p.x<1 and p.y<6)

def tail_outline(inset):
    # The ribs follow the R13 return onto the PCIe edge, tangent at Z=299.
    blank=box(-5,0,0,117.5-inset,52,312-inset)
    return fil(blank,13-inset,Y,lambda p:p.x>108 and p.z>308)

def end_panel(g,key,label,blank,recess,axes,radius,end_z):
    # Leave a continuous web between the raised ribs. Soften their exposed edges.
    z=blank.BoundBox.ZMin-1
    ribs=[box(-5,h,z,119,RIB_HEIGHT,15) for h in RIB_Y]
    wall=blank.cut(recess.cut(ribs)).removeSplitter()
    lips=[e for e in wall.Edges if e.BoundBox.XLength>2 and e.BoundBox.ZLength<1e-6
          and abs(e.CenterOfMass.z-end_z)<1e-6
          and any(abs(e.CenterOfMass.y-h)<1e-6 for y in RIB_Y for h in (y,y+RIB_HEIGHT))]
    base=g.newObject('Part::Feature',key+'Blank')
    base.Label=label+'  ·  未开孔'
    base.Shape=wall.makeChamfer(.18,lips)
    paint(base,black)
    base.Visibility=False
    # Keep the recesses registered to the editable boss axes in both documents.
    bores=[]
    for x,y in axes:
        hole=g.newObject('Part::Cylinder','BossBore')
        hole.Label='安装柱让位  ·  '+x
        hole.Radius=radius
        hole.Height=15
        hole.Placement=A.Placement(V(0,0,z),A.Rotation())
        hole.setExpression('Placement.Base.x',x)
        hole.setExpression('Placement.Base.y',y)
        hole.Visibility=False
        bores.append(hole)
    tool=g.newObject('Part::Compound',key+'Bores')
    tool.Label=label+'  ·  安装柱让位'
    tool.Links=bores
    tool.Visibility=False
    ob=g.newObject('Part::Cut',key)
    ob.Label=label
    ob.Base=base
    ob.Tool=tool
    ob.setExpression('Placement.Base.z',body)
    paint(ob,black)
    physical.append(ob)
    return base.Shape

def end_panels(g,inside):
    # Keep the short return beyond the HDMI jack. The stepped bay below
    # the fourth rib exposes only the heatpipes, inner posts and video ports.
    field=rolled(4.6)
    io=inside.common(box(-4,0,3.2,117,45.5,END_WALL))
    bay=panel([(28.5,21.8),(104.5,21.8),(104.5,30.5),(114,30.5),
               (114,47),(28.5,47)],2,5,Z)
    recess=field.common(box(-4,0,3.2,117,46,RELIEF))
    pads=[cyl(RX[x],RX['OutsideY'],2,3.85,5) for x in ('OutsideA','OutsideB')]
    end_panel(g,'PortGrille','I/O 端  ·  折形封板与横筋',io.cut(bay),recess.cut(pads),
              mounts[4:],3,3.2)

    tail=inside.common(tail_outline(0)).cut(tail_outline(END_WALL))
    tail=tail.common(box(-4,0,299,117,50,13))
    recess=field.cut(tail_outline(RELIEF)).common(box(-4,0,299,117,46.8,13))
    # Raised strip joins the three mounting pads across the rounded end.
    y=RX['TopRowY']
    xs=[RX['TailX']+i*RX['TailPitch'] for i in range(3)]
    rail=box(xs[0],y-2.9,307,xs[-1]-xs[0],5.8,5)
    pads=[rail]+[cyl(x,y,307,3.95,5) for x in xs]
    tail_blank=end_panel(g,'TailGrille','卡尾  ·  封板与三孔加强筋',tail.fuse(pads),recess.cut(pads),
                         [(x,'RX.TopRowY') for x in tails],3.55,312)
    add(g,'SideRibs','PCIe 侧  ·  连续封板与双排风窗',pcie_skirt(tail_blank),black)

def pcie_skirt(tail):
    # IMG_1430 / IMG_1431: sweep the tail's tangent face to continue both
    # the solid web and the exact rib bevels onto the PCIe side.
    start=3.2+END_WALL
    stop=tail.BoundBox.ZMin
    profile=next(f for f in tail.Faces if f.BoundBox.ZMax<stop+1e-6)
    skirt=profile.extrude(-Z*(stop-start))
    edge=RIB_Y[3]+RIB_HEIGHT
    def window(z1,z2):
        return fil(box(109,edge,z1,5,30,z2-z1),1,X,lambda p:p.y<edge+1)
    # Four long ribs span the two openings. The remaining short ribs stay
    # on the I/O return, the centre foot above the PCB and the tail support.
    return cut(skirt,window(15.5,145.5),window(160.5,283),
               box(109,30.5,start-1,5,21,15),box(109,45.6,140,5,6,25)).removeSplitter()

def cover(g):
    outer=fil(rolled(0),13,Y,lambda p:p.x>110 and p.z>310)
    # Chamfer the solid first. OCCT follows the tangent edges around both
    # rolls, leaving conical transitions instead of a rectangular notch.
    ends=[e for e in outer.Edges if abs(e.CenterOfMass.y-1.2)<1e-6
          and e.BoundBox.ZLength<1e-6]
    outer=outer.makeChamfer(BEVEL,ends)
    front=next(f for f in outer.Faces if abs(f.CenterOfMass.y-1.2)<1e-6)
    inside=rolled(2.4)
    skin=outer.cut(inside)
    frame=skin.common(box(-5,0,0,118,22.3,313))
    openings=[cyl(56,-1,z,47.6,26,Y) for z in fans]
    frame=cut(frame,*openings,plate(98,0,10.5,1.9,6,5.8,.88),
              plate(94.5,0,10.5,1.9,6,5.8,.88),plate(101.5,0,10.5,1.9,6,5.8,.88))
    add(g,'FanCover','风扇罩  ·  卷边 R14 / 端部倒角 / 3 × Ø95.2',frame,shell)
    # Clip the painted lines to the flat face so none overhang the bevel.
    lines=[box(12,1,102.3,82,.2,1.05),box(12,1,201.45,100.5,.2,1.05),
           box(11,1,3.2,1.15,.2,308.8),box(94,1,90,1,.2,222),
           box(102,1,81,10.5,.2,1)]
    elbow=ring(102,1,90,9,8,.2).common(box(92,0,80,10,2,10))
    lines.append(elbow)
    pin=lines[0].fuse(lines[1:]).common(front.extrude(-Y*.2)).cut(openings).removeSplitter()
    add(g,'Trim','正面银色分隔线',pin,accent)
    # Power-side pillars extend the rolled edge down to the board.
    supports=[skin.common(box(-4,22.3,z,2.4,h,w)) for z,w,h in [(3.2,21,23.2),(139,15,23.2),(289.5,22.5,26.8)]]
    supports[-1]=cut(supports[-1],*[cyl(-5,y,z,1.15,6,X) for y in [29.5,35] for z in [294,299,304]])
    add(g,'SideSupports','供电侧  ·  两段排风窗 / 中柱',bundle(supports),shell)
    end_panels(g,inside)


def fan_blade(sign):
    # Cambered radial sections twist and sweep toward the tip.
    def pt(r,angle,h):
        a=m.radians(angle*sign)
        return V(r*m.cos(a),h,r*m.sin(a))
    wires=[]; caps=[]
    for r,lead,sweep,tilt in [(15.36,0,21,4),(22,3,25,6.2),(32,11,27.5,8.2),(40,23,27.5,9.1),(45.32,37,26,8.6)]:
        def surface(offset,t):
            return pt(r,lead+sweep*t,10+tilt*(t-.5)-1.85*m.sin(t*m.pi)+offset)
        def curve(offset):
            sp=P.BSplineCurve()
            sp.interpolate([surface(offset,t/8) for t in range(9)])
            return sp.toShape()
        lo,hi=curve(-.42),curve(.42)
        caps.append(P.makeRuledSurface(lo,hi))
        wires.append(P.Wire([lo,P.makeLine(surface(-.42,1),surface(.42,1)),hi.reversed(),
                             P.makeLine(surface(.42,0),surface(-.42,0))]))
    loft=P.makeLoft(wires,False,False)
    s=P.makeSolid(P.makeShell(loft.Faces+[caps[0],caps[-1]]))
    if s.Volume < 0: s.reverse()
    return s

def rotors(g):
    for i,z in enumerate(fans):
        blade=fan_blade(-1 if i==1 else 1)
        blades=[]
        for j in range(11):
            b=blade.copy()
            b.rotate(V(),Y,j*360/11+13*i)
            blades.append(b)
        blades.extend([cyl(0,2.6,0,15.35,15.8,Y),ring(0,3.75,0,46.45,45.35,10.6)])
        add(g,'Rotor','风扇 %d  ·  11 叶%s'%(i+1,' / 反向' if i==1 else ''),bundle(blades),dark,56,0,body+' + %g mm'%z)
        add(g,'RotorCap','轮毂 %d'%(i+1),cyl(56,2.1,z,14.85,.5,Y),gun)
        ticks=[ring(56,1.95,z,14.5,14,.15)]
        for j in range(36):
            t=box(68,1.95,z-.13,1.35,.15,.26)
            t.rotate(V(56,0,z),Y,j*10)
            ticks.append(t)
        add(g,'HubIndex','轮毂刻线 %d'%(i+1),bundle(ticks),metal)


# Small polygonal legends, drawn on the rolled lip and the hub faces.
alphabet={
    'R':('00 08 78 96 94 82 72 90 60 42 22 20','24 74 76 26'),
    'A':('00 38 68 90 70 62 32 20','34 64 55 46'),
    'D':('00 08 78 96 92 70','22 72 76 26'),
    'E':('00 08 98 96 26 25 75 73 23 22 92 90',),
    'O':('20 02 06 28 78 96 92 70','22 72 76 26'),
    'N':('00 08 28 73 78 98 90 70 25 20',),
    'P':('00 08 78 96 94 72 22 20','24 74 76 26'),
    'I':('00 08 28 20',),
    'M':('00 08 28 54 78 98 90 70 74 51 24 20',),
    'S':('00 02 72 73 13 04 07 18 98 96 26 25 85 94 91 80',),
    'U':('20 02 08 28 22 72 78 98 92 70',)
}

def letters(word,start,width,v,h,plane,level,depth):
    units=sum(4 if c=='I' else 11 for c in word)-2
    scale=width/units
    made=[]
    for char in word:
        layers=[]
        for line in alphabet[char]:
            points=[]
            for pair in line.split():
                u=start+int(pair[0])*scale
                t=v+h*int(pair[1])/8
                points.append((t if plane==X else -t,u))
            layers.append(panel(points,level,depth,plane))
        made.append(layers[0] if len(layers)==1 else cut(*layers))
        start+=scale*(4 if char=='I' else 11)
    return bundle(made)

def legends(g):
    surface=ring(10,15.2,5,14.08,14,304,Z)
    for word,start,width,v,h,c in [('RADEON',24,85,6.3,7,accent),('PRIME',140,148,3.2,10.1,black)]:
        stamp=letters(word,start,width,v,h,X,-5,12)
        add(g,'LipPrint',word+'  ·  侧标',stamp.common(surface),c)
    for i,z in enumerate(fans):
        glyph=letters('ASUS' if i==1 else 'PRIME',-10.3,20.6,-1.5,3,Y,1.96,.14)
        glyph.rotate(V(),Y,[51,-41,55][i])
        glyph.translate(V(56,0,z))
        add(g,'Roundel','扇心字标  ·  '+str(i+1),glyph,accent)

def cooling(g):
    # Two fin banks and open bypass. Fins are simplified in pitch, and the
    # transverse collector bars stand in for the buried part of the heatpipes.
    # Relieve the last fin and collector where the end wall wraps around.
    clearance=tail_outline(END_WALL)
    flakes=[]
    for start,n in [(8,62),(167,69)]:
        for k in range(n):
            z=start+k*2.02
            h=13 if z<218 else 21
            fin=box(3,19.3,z,105.5,h,.39)
            flakes.append(fin.common(clearance) if z>299 else fin)
    add(g,'Fins','散热鳍片  ·  两组，节距简化',bundle(flakes),alu)
    headers=[box(4,32.3,8,104,2.4,124),box(15,32.3,167,93,2.4,50),
             box(11,40.3,218,97,2.3,88).common(clearance),box(25,34.7,55,77,10.9,74)]
    add(g,'ColdPlate','均热底座与集管  ·  简化',bundle(headers),metal)
    tubes=[]
    for x in [14,23,32,80,89,98]:
        wire=P.BSplineCurve()
        wire.interpolate([V(x,y,z) for y,z in [(23,133),(23,136),(30,149),(30,159),(29,166)]])
        start=wire.value(wire.FirstParameter)
        c=P.Wire([P.makeCircle(2.55,start,wire.tangent(wire.FirstParameter)[0])])
        tubes.append(P.Wire([wire.toShape()]).makePipeShell([c],True,False))
    # Two visible returns in IMG_1438. Tangent quarter bends meet the first fin.
    for a,b in [(V(38,24.45,8),V(66,28.5,8)),(V(72,28.5,8),V(98,24.45,8))]:
        u=(b-a).normalize()
        r=4
        mid=r/m.sqrt(2)
        p,q=a+(u-Z)*r,b-(u+Z)*r
        path=P.Wire([P.Arc(a,a+u*(r-mid)-Z*mid,p).toShape(),P.makeLine(p,q),
                     P.Arc(q,b-u*(r-mid)-Z*mid,b).toShape()])
        tubes.append(path.makePipeShell([P.Wire([P.makeCircle(2.5,a,-Z)])],True,False))
    add(g,'Heatpipes','中段与接口端热管  ·  走向示意',bundle(tubes),metal)
    add(g,'EndTrim','背板尾段  ·  侧饰条',plate(-2.7,38.8,222.5,4.7,10.4,64,1.2),gun)
    add(g,'Bridge','背板尾侧支撑',box(100,42.6,221,8,6.9,70),black)

def board(g):
    # Independent cut edge and short/long fingers of the x16 connector.
    mid='RX.PcieMidY'
    slab=panel([(-2.5,2.5),(120.8,2.5),(120.8,16),(113,16),(113,34),
                (121,34),(121,41),(113,41),(113,216),(110,219),
                (0,219),(-2.5,216)]+([] if XT else [(-2.5,173),(7,173),(7,161),(-2.5,161)]),-.8,1.6)
    add(g,'Board','PCB  ·  供电侧轮廓 / PCIe 侧台阶',slab,pcb,y=mid)
    slot='RX.SeatZ + RX.PcieStart'
    edge=panel([(113,0),(125.2,0),(126,.8),(126,10.7),(125.3,11.4),
                (119,11.4),(119,13.3),(125.3,13.3),(126,14),(126,85.4),
                (125.3,86.1),(119,86.1),(119,88.6),(124.5,88.6),(124.5,95.7),
                (121,97.8),(121,92.3),(113,92.3)],-.8,1.6)
    add(g,'CardEdge','PCIe x16  ·  键槽与尾钩',edge,pcb,y=mid,z=slot)
    pads=[]
    for cnt,z in [(11,.35),(71,13.7)]:
        for i in range(cnt):
            for y in [-.835,.8]:
                pads.append(box(121.5,y,z+i,4.3,.035,.67))
    add(g,'Contacts','金手指  ·  双面触点示意',bundle(pads),gold,y=mid,z=slot)
    add(g,'Components','板上元件  ·  位置示意',bundle(
        cyl(7,37,z,3.45,8.8,Y) for z in [31,39,61,70,99,107,119,132,152]+([] if XT else [160])),gun)

def back(g):
    bolt=[(4,10),(21,9),(108,10),(101,157),(11,151),(9,296),(98,296),
          (34,210),(89,210),(42,183)]
    # Outline includes the recessed PCIe edge and the pass-through opening.
    bp=panel([(0,2.5),(119,2.5),(121,4.5),(121,16.5),(112,16.5),
              (112,297),(109,305),(103,310),(98,312),(-1.5,312),
              (-4,309.5),(-4,224),(8.5,224),(8.5,159),(-4,159),(-4,6)],49.5,1.5)
    hole=plate(11,48,232,86,5,56,9)
    window=panel([(31,77),(38,70),(52,79),(75,79),(89,70),(96,77),(87,92),(87,114),
                  (96,129),(89,136),(75,127),(52,127),(38,136),(31,129),(40,114),(40,92)],48,5)
    bp=cut(bp,hole,window,*[cyl(x,48,z,3.15,5,Y) for x,z in bolt])
    add(g,'BackPlate','铝背板  ·  尾部贯穿窗 / 供电缺口',bp,shell)
    heads=[]
    for x,z in bolt:
        h=cyl(x,48.2,z,2.83,2.7,Y)
        heads.append(cut(h,box(x-.32,50,z-1.65,.64,2,3.3),box(x-1.65,50,z-.32,3.3,2,.64)))
    add(g,'Fixings','背板  ·  沉头紧固件',bundle(heads),alu)
    # Recessed stamped retention spring, within the overall 50 mm envelope.
    retention=panel([(33,77),(38,72),(52,81),(75,81),(89,72),(94,77),(85,92),(85,114),
                     (94,129),(89,134),(75,125),(52,125),(38,134),(33,129),(42,114),(42,92)],48.2,1.3)
    screws=[(38,77),(89,77),(38,129),(89,129)]
    retention=cut(retention,plate(48,47,89,31,5,28,6),*[cyl(x,47,z,2.4,4,Y) for x,z in screws])
    add(g,'Spring','核心背面  ·  固定弹片',retention,metal)
    add(g,'SpringBolts','核心  ·  四角固定',bundle(cyl(x,47.4,z,2.15,3.2,Y) for x,z in screws),alu)
    add(g,'Core','背面  ·  核心开口',plate(49,47.4,90,29,1.9,26,4),pcb)
    add(g,'Interposer','核心  ·  外缘金属触点',bundle(box(x,49.3,93+j*2,3,.25,.9)
        for x in (50,74) for j in range(11)),alu)

def ports(g):
    for i in range(1,5):
        # Actual mating outline, not the much larger cable overmould.
        if i==4:
            points=[(-7.55,2.8),(7.55,2.8),(7.55,-.75),(5.55,-2.8),(-5.55,-2.8),(-7.55,-.75)]
        else:
            points=[(-8.1,3.05),(8.1,3.05),(8.1,-3.05),(-6.05,-3.05),(-8.1,-1)]
        casing=panel(points,0,14,Z).cut(panel([(x*.936,y*.84) for x,y in points],-.1,8.6,Z))
        xp='RX.PortX'+str(i)
        zp=face+' - RX.PortProjection'
        add(g,'Video','HDMI  ·  04' if i==4 else 'DisplayPort  ·  0%d'%i,casing,accent,xp,'RX.PortY',zp)
        add(g,'Tongue','接口舌片  ·  0%d'%i,box(-5.75,-.42,1.1,11.5,.84,7.4),black,xp,'RX.PortY',zp)
    # For fit purposes these are locating axes with blind pilot holes.
    for j,(x,y) in enumerate(mounts):
        boss=cyl(0,0,0,3,7.6).cut(cyl(0,0,-.2,1.4,6.2))
        add(g,'IOStand','挡板安装位  ·  '+('内排 ' if j<4 else '外排 ')+str(j+1 if j<4 else j-3),
            boss,alu,x,y,face)
    for j,x in enumerate(tails):
        tip=cyl(0,0,-5,3.55,5).cut(cyl(0,0,-4.4,1.4,5))
        add(g,'TailBoss','尾孔  ·  '+str(j+1),tip,metal,x,'RX.TopRowY',
            face+' + RX.CardLength - RX.TailRecess')
    for j,k in enumerate(SOCKETS):
        a=box(0,-4.9,-9,12.8,9.8,18)
        sockets=[]
        pins=[]
        for row in [-2.1,2.1]:
            for col in [-6.3,-2.1,2.1,6.3]:
                sockets.append(box(-1,row-1.84,col-1.84,10,3.68,3.68))
                pins.append(box(2,row-.48,col-.48,7,.96,.96))
        zp=face+' + RX.'+k
        add(g,'PowerSocket','PCIe 8-pin  ·  '+str(j+1),cut(a,*sockets),dark,'RX.SocketX','RX.SocketY',zp)
        add(g,'PinSet','接点  ·  '+str(j+1),bundle(pins),accent,'RX.SocketX','RX.SocketY',zp)

def stock(g):
    blank=panel([(20,12.5),(23,12.5),(25,10),(130,10),(134,14),(140,14),
                 (140,23),(133,23),(130,26),(130,31),(133,34),(140,34),
                 (140,43),(134,43),(130,47.5),(20,47.5)],-1,1,Z)
    tools=[box(x-9.3,38.4,-2,18.6,7.4,4) for x in (39,60,81,103)]
    holes=[(RX[x[3:]],RX[y[3:]]) for x,y in mounts]
    tools.extend(cyl(x,y,-2,1.65,4) for x,y in holes)
    for k in range(15):
        x=30.4+6.02*k
        tools.append(fil(box(x-2.17,21 if k in (1,2,8,9) else 12.7,-2,4.34,
                             16 if k not in (1,2,8,9) else 7.7,4),.75,Z))
    for x,w in [(28,10),(49,12),(70.5,12),(92,12),(113.5,12)]:
        tools.append(box(x-w/2,31.8,-2,w,4.6,4))
    wing=cut(box(20,12.5,-11.7,1,35,10.7),
             cyl(19,29,-5.7,2.2,3,X),box(19,15,-12,3,3.5,4),box(19,39,-12,3,3.5,4))
    add(g,'StockIO','原厂双槽挡板  ·  外廓参考 / FF04 拆除',cut(blank,*tools).fuse(wing),metal,z=face)
    add(g,'StockHeads','挡板螺钉  ·  六处',bundle(cyl(x,y,-2.1,2.6,1.1) for x,y in holes),gun,z=face)

fans=(55,154.5,254)
mounts=[('RX.InnerX'+str(i),'RX.InnerY') for i in range(1,5)]+[('RX.Outside'+a,'RX.OutsideY') for a in 'AB']
tails=['RX.TailX','RX.TailX + RX.TailPitch','RX.TailX + 2 * RX.TailPitch']

def create():
    global doc,rx,physical,assembly
    doc=A.newDocument(NAME)
    rx=doc.addObject('App::VarSet','RX')
    rx.Label='00   |   实卡校正    RX    ·    mm'
    controls()
    card=doc.addObject('App::Part','Card')
    card.Label='01   |   ASUS PRIME RX 9070'+(' XT' if XT else '')+' OC    ·    拆挡板'
    assembly=[group(card,k,t) for k,t in [
        ('Casework','01    外罩与格栅'),('Fans','02    三风扇'),('Cooler','03    散热组件'),
        ('Electronics','04    PCB 与 PCIe'),('Rear','05    金属背板'),('Connections','06    I/O、双 8-pin 与两端固定')]]
    physical=[]
    for fun,grp in zip([cover,rotors,cooling,board,back,ports],assembly):
        fun(grp)
    legends(assembly[0])
    bracket=doc.addObject('App::DocumentObjectGroup','Factory')
    bracket.Label='02   |   原厂挡板    ·    仅作外形参考'
    stock(bracket)
    doc.recompute()
    bracket.Visibility=False
    for o in physical+bracket.Group:
        assert 'Invalid' not in o.State and o.Shape.isValid() and o.Shape.Solids,(o.Name,o.State)
        assert all(s.isClosed() and s.Volume>0 for s in o.Shape.Solids),o.Name
    print('Card:',card.Shape.BoundBox,len(physical),flush=True)
    view=G.activeDocument().activeView()
    view.setCameraOrientation(A.Rotation(V(0,0,1),V(-1,0,0),V(-.45,-1,-.38),'ZYX'))
    view.fitAll()
    return doc

def check_assembly():
    case=A.openDocument(str(CASE))
    items=[o for o in case.Objects if 'PartID' in o.PropertiesList and o.BuildSet=='Main']
    assert len(items)==18
    A.setActiveDocument(doc.Name)
    housing=doc.addObject('App::DocumentObjectGroup','Chassis')
    housing.Label='03   |   FF04 · SFX 外向进风    ·    18 件静态参考'
    if XT: housing.Label+='    ·    XT 暂停支持'
    for item in sorted(items,key=lambda i:i.PartID):
        o=add(housing,'Frame'+item.PartID[:2],item.Label,item.Shape,'99afbd',z=0)
        o.ViewObject.Transparency=82
        if item.PartID[:2] in ['02','16']:
            paint(o,'df9153')
            o.ViewObject.Transparency=15
        elif item.PartID[:2] in ['01','17','18']:
            o.Visibility=False
    leads=doc.addObject('App::DocumentObjectGroup','Adapters')
    leads.Label='04   |   180° 弯头与线束通道    ·    沿卡长宽度待测'
    for i,k in enumerate(SOCKETS):
        # Width is driven by RX.PlugWidth. W and B overhangs are physical measurements.
        # The last 40 mm on the XT-only route is a proposed wire corridor, not rigid plastic.
        sx,sy=RX['SocketX'],RX['SocketY']
        edge=-4-RX['Outboard']
        rear=51+RX['RearOverhang']
        run=([(55,59),(14.65,59),(14.65,52)] if k=='XTNear' else [(55,52)])
        outline=[(edge,sy-8),(edge,rear),(55,rear)]+run+[(-7,52),(-7,sy+8),(sx,sy+8),(sx,sy-8)]
        loop=[V(x-sx,y-sy,0) for x,y in outline]
        profile=doc.addObject('Part::Feature','AdapterProfile')
        profile.Label='接头和走线断面 '+str(i+1)
        profile.Shape=P.Face(P.makePolygon(loop+[loop[0]]))
        profile.setExpression('Placement.Base.x','RX.SocketX')
        profile.setExpression('Placement.Base.y','RX.SocketY')
        profile.setExpression('Placement.Base.z',face+' + RX.'+k+' - RX.PlugWidth / 2')
        profile.Visibility=False
        lead=leads.newObject('Part::Extrusion','Lead')
        lead.Label=('XT 额外接头 · 线束绕过主板孔' if k=='XTNear' else '回折接头 '+k)
        lead.Base=profile
        lead.DirMode='Custom'
        lead.Dir=Z
        lead.Solid=True
        lead.setExpression('LengthFwd','RX.PlugWidth')
        paint(lead,'ef9539' if k!='XTNear' else 'e46a46')
    probes=doc.addObject('App::DocumentObjectGroup','Probes')
    probes.Label='05   |   假设 Ø3 光杆    ·    穿孔检查 / 非螺纹规格'
    for j,(x,y) in enumerate(mounts+[(x,'RX.TopRowY') for x in tails]):
        add(probes,'PinGauge','孔位检查  ·  '+str(j+1),cyl(0,0,0,1.5,4 if j<6 else 6),
            'ff5042',x,y,face+' - 4 mm' if j<6 else face+' + RX.CardLength')
    doc.recompute()
    probes.Visibility=False
    A.closeDocument(case.Name)
    A.setActiveDocument(doc.Name)
    doc.recompute()
    view=G.activeDocument().activeView()
    view.setCameraOrientation(A.Rotation(V(),V(0,0,1),V(-.57,-1,.48),'ZYX'))
    view.fitAll()
    doc.saveAs(str(CAD/('FF04_'+MODEL+'_Check.FCStd')))

def export_step():
    export=A.newDocument('CardExport')
    items=[]
    for o in physical:
        item=export.addObject('Part::Feature',o.Name)
        item.Shape=o.Shape
        item.ViewObject.ShapeColor=o.ViewObject.ShapeColor
        items.append(item)
    export.recompute()
    Import.export(items,str(STEP/(NAME+'.step')))
    A.closeDocument(export.Name)
    A.setActiveDocument(doc.Name)

def run():
    CAD.mkdir(exist_ok=True,parents=True)
    STEP.mkdir(exist_ok=True,parents=True)
    G.showMainWindow()
    create()
    doc.saveAs(str(CAD/(NAME+'.FCStd')))
    export_step()
    check_assembly()

if __name__=='__main__':
    try:
        run()
    except BaseException:
        traceback.print_exc()
        os._exit(1)
    os._exit(0)
