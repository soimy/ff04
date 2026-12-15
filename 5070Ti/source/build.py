"""FreeCAD GUI Python. Rebuild FF04 mechanical assemblies and print masters.
Inputs are intermediate BReps from solids.py, never required to edit the saved CAD.
"""
import FreeCAD as App, FreeCADGui as Gui, Part, Sketcher, PartDesign, MeshPart
from pathlib import Path
import sys,os,math,json,traceback
V=App.Vector
WORK=Path(sys.argv[1]).resolve()
WORK.mkdir(exist_ok=True,parents=True)
MODEL='FF04_PRIME_5070Ti'
MANIFEST=json.loads((WORK/'inventory.json').read_text())
LOG=open(WORK/(MODEL+'.log'),'w')
def log(*args):print(*args,file=LOG,flush=True)
def rotation(i):
    rows=MANIFEST[i]['local_to_case']
    return App.Placement(App.Matrix(*[a for row in rows for a in row],0,0,0,1))
shell=(.225,.275,.328)
rim=(.325,.389,.45)
plate=(.68,.729,.757)
orange=(.932,.365,.135)
dark=(.135,.172,.205)
brass=(.845,.613,.285)
teal=(.119,.589,.592)
finished=[]
def add(kind,key,label):
    o=d.addObject(kind,key)
    o.Label=label
    return o
def group(key,label):
    return add('App::DocumentObjectGroup',key,label)
def param(name,value,label,cat,expr=None):
    cfg.addProperty('App::PropertyLength',name,cat,label)
    setattr(cfg,name,value)
    if expr:
        cfg.setExpression(name,expr)
        cfg.setEditorMode(name,1)
def settings():
    global cfg
    cfg=add('App::VarSet','Fit','00  |  显卡与开孔参数 · Fit  [mm]')
    a,b,c,e='01 GPU  显卡','02 Power  供电','03 Mount  固定','04 Derived  联动'
    param('CardLength',304,'含公称外廓，I/O 端沿 +Z',a)
    param('CardWidth',126,'含金手指方向，沿 X',a)
    param('CardThickness',50,'风扇至背板，沿 Y',a)
    param('PortPlane',44,'显卡外廓起点到机箱底面的距离',e,'44 mm')
    param('TailGap',0.,'卡尾至顶框的装配余量',a)
    param('FrameLevel',348,'顶框下表面 Z',e,'PortPlane + CardLength + TailGap')
    param('EdgeX',0,'左侧显卡外缘，金手指基准 X=126',e,'126 mm - CardWidth')
    param('FirstSocket',203,'从显卡 I/O 端面到靠近该端的插座中心，沿 Z',b)
    param('PlugWidth',21,'单只插头沿卡长方向的外宽，含凸缘',b)
    param('SocketY',41,'插座沿卡厚方向的中心，机箱前表面 Y=0',b)
    param('MountRadius',1.75,'显卡螺钉净孔半径',c)
    param('OutsideA',25,'靠风扇一排，第一个固定孔全局 X',c)
    param('OutsideB',88,'靠风扇一排，第二个固定孔全局 X',c)
    param('OutsideY',20,'靠风扇一排，全局 Y',c)
    param('InnerY',34,'靠近视频接口的四孔行，全局 Y',c)
    param('TopRowY',39.5,'卡尾固定孔行，全局 Y；需实测',c)
    d.recompute()
def color(o,rgb):
    o.ViewObject.ShapeColor=rgb
    o.ViewObject.DisplayMode='Shaded'
    o.ViewObject.LineWidth=1.
    o.ViewObject.LineColor=(.067,.085,.106)
    o.ViewObject.Deviation=.13
    o.ViewObject.AngularDeflection=8.
    return o
def done(o,key,label,g,rgb,src=None,active=True,changed=False):
    o.Label=label
    for k,v in [('PartID',key),('SourceSTL',MANIFEST[src]['file'] if src is not None else '5070 Ti'),('BuildSet','Main' if active else 'Option')]:
        o.addProperty('App::PropertyString',k,'FF04')
        setattr(o,k,v)
    g.addObject(o)
    color(o,rgb)
    o.Visibility=active
    finished.append((o,key,active,changed))
    log('feature',key)
    return o
def feature(name,label,shape):
    o=add('Part::Feature',name,label)
    o.Shape=shape
    return o
def recovered(i,name=None):
    key=name or 'P%02d'%i
    o=feature('Recovered'+key,'实测轮廓 · '+key,Part.read(str(WORK/(key+'.brep'))))
    if i is not None:o.Placement=rotation(i)
    return o
def at(o,x,y,z):
    xyz=[]
    for key,val in zip('xyz',(x,y,z)):
        xyz.append(0. if isinstance(val,str) else float(val))
    pl=o.Placement;pl.Base=V(*xyz);o.Placement=pl
    for axis,val in zip('xyz',(x,y,z)):
        if isinstance(val,str):o.setExpression('Placement.Base.'+axis,val)
    return o
def drive(o,k,val):
    if isinstance(val,str):o.setExpression(k,val)
    else:setattr(o,k,val)
def box(key,label,p,size):
    o=add('Part::Box',key,label)
    at(o,*p)
    for k,v in zip(('Length','Width','Height'),size):drive(o,k,v)
    return o
def cyl(key,label,p,r,h):
    o=add('Part::Cylinder',key,label)
    at(o,*p);drive(o,'Radius',r);drive(o,'Height',h)
    return o
def hide(*items):
    for item in items:item.Visibility=False
def compound(key,label,tools):
    if len(tools)==1:return tools[0]
    t=add('Part::Compound',key,label)
    t.Links=tools;hide(*tools)
    return t
def fuse(key,label,*parts):
    t=add('Part::MultiFuse',key,label)
    t.Shapes=parts;t.Refine=True;hide(*parts)
    return t
def cut(key,label,body,*tools):
    t=compound(key+'Tools',label+' · 刀具',tools)
    o=add('Part::Cut',key,label)
    o.Base=body;o.Tool=t;o.Refine=True;hide(body,t)
    return o
def point(x,y):return V(x,y,0)
def sketch(key,label,origin=(0,0,0),rot=None):
    sk=add('Sketcher::SketchObject',key,label)
    sk.Placement=App.Placement(V(*origin),rot or App.Rotation())
    sk.ViewObject.LineWidth=1.
    return sk
def poly(sk,points):
    pts=[point(*p) for p in points]
    ids=sk.addGeometry([Part.LineSegment(a,b) for a,b in zip(pts,pts[1:]+pts[:1])],False)
    # Preserve connectivity when a recovered profile vertex is moved in Sketcher.
    sk.addConstraint([Sketcher.Constraint('Coincident',a,2,b,1) for a,b in zip(ids,ids[1:]+ids[:1])])
def bores(sk,holes):
    for x,y,r in holes:
        j=sk.addGeometry(Part.Circle(point(x,y),V(0,0,1),r),False)
        sk.addConstraint([Sketcher.Constraint('DistanceX',j,3,float(x)),Sketcher.Constraint('DistanceY',j,3,float(y)),Sketcher.Constraint('Radius',j,float(r))])
def slot(sk,p1,p2,r,smooth=False):
    a,b=point(*p1),point(*p2)
    u=b-a;u.normalize();u=u*r
    v=V(-u.y,u.x,0)
    # Both circular edges run counter-clockwise.
    ids=sk.addGeometry([Part.LineSegment(a-v,b-v),Part.Arc(b-v,b+u,b+v),
                        Part.LineSegment(b+v,a+v),Part.Arc(a+v,a-u,a-v)],False)
    sk.addConstraint([Sketcher.Constraint('Tangent' if smooth else 'Coincident',i,2,j,1) for i,j in zip(ids,ids[1:]+ids[:1])])
def pad(sk,key,label,height):
    o=add('Part::Extrusion',key,label)
    o.Base=sk;o.DirMode='Normal';o.Solid=True
    drive(o,'LengthFwd',height);hide(sk)
    return o
def rounded(x,y,z,l,w,h,r):
    a=Part.makeBox(l,w,h,V(x,y,z))
    return a.makeFillet(r,[e for e in a.Edges if e.BoundBox.ZLength>h-.001])
def housing(i):
    return recovered(i)
def foundation():
    base=recovered(0)
    done(base,'01_Base','01  底座 · Base',lower,shell,0)
    # Plate and original C14 surround meet at a straight section clear of all bores.
    left=box('PlateBlank','显卡端板 · 毛坯',(10.1,10.1,40),(116,41.8,3.5))
    ac=recovered(10,'AC')
    blank=fuse('RearBlank','端板与 C14 座',left,ac)
    mounting=sketch('PlateFixing','底板连接孔',(0,0,39))
    bores(mounting,[(14,14,1.8),(14,42,1.8),(100,14,1.8),(120,42,1.8),(123,13.75,1.8)])
    tools=[pad(mounting,'PlateFixingTool','安装孔 · Ø3.6',6)]
    video=sketch('VideoOut','3 × DP + HDMI',(0,0,39))
    for x in [38,59,80,102]:
        w,h=(18,6)
        poly(video,[(x-w/2,42-h/2),(x+w/2,42-h/2),(x+w/2,42+h/2),(x-w/2,42+h/2)])
    tools.append(pad(video,'DisplayOpenings','视频接口窗口',6))
    for j,x in enumerate([38,59.25,80.5,102]):
        tools.append(cyl('InnerBolt','内排 %d'%(j+1),(x,'Fit.InnerY',39),'Fit.MountRadius',6))
    for k in 'AB':
        x='Fit.Outside'+k
        tools.append(cyl('OuterBolt','外排 '+k,(x,'Fit.OutsideY',39),'Fit.MountRadius',6))
    p=cut('VideoPlate','视频接口与显卡安装孔',blank,*tools)
    global interface
    interface=p
    done(p,'02_GPU_IO','02  显卡端板与电源座 · I/O',lower,plate,10)
    s=sketch('BoardSupport','主板 L 托架 · 轮廓',(10.2,68,32))
    poly(s,[(0,0),(14.6,0),(14.6,42),(179.6,42),(179.6,71.798),(0,71.798)])
    bores(s,[(4.8,5,1.8),(4.8,67,1.8),(174.8,47,1.8),(174.8,67,1.8)])
    for j in range(8):
        x=20.86+19.2857*j
        slot(s,(x-3.5355,57.70),(x+3.5355,50.63),3.5)
    done(pad(s,'BoardL','主板支承',5),'03_Board','03  主板 L 托架 · ITX',lower,plate,11)

def spines():
    # CPU side of the sandwich at Y=58. Sketch axes are chassis X and Z.
    rot=App.Rotation(V(1,0,0),90)
    s=sketch('SpineBaseSketch','下中梁 · 板边与固定孔',(0,58,0),rot)
    outline=[(0,0),(0,49.8),(22.07,49.8),(22.07,68.2),(9.07,68.2),(9.07,86.8),
             (22.07,86.8),(22.07,106.2),(9.07,106.2),(9.07,124.8),(22.07,124.8),
             (22.07,144.2),(9.07,144.2),(9.07,162.8),(22.07,162.8),(22.07,179.6),
             (51.385,179.6),(62.385,168.6),(144.76,168.6),(155.76,179.6),
             (200.97,179.6),(200.97,0),(184.67,0),(171.07,13.6),(56.07,13.6),(39.75,0)]
    def low(points):poly(s,[(round(10.2+v,4),round(233.07-u,4)) for u,v in points])
    low(outline)
    low([(51.07,168.6),(45.07,174.6),(50.73,174.6),(56.73,168.6)])
    low([(150.41,168.6),(156.41,174.6),(162.07,174.6),(156.07,168.6)])
    bores(s,[(x,36,1.8) for x in (13,120,187)]+[(x,217.5,1.8) for x in (88.6,125.8,163)]+
          [(20.15,197.10,1.8),(177.63,197.10,1.8),(177.63,65.02,1.8),(20.15,42.16,1.8),
           (133.38,186.05,1.75),(133.33,78.95,1.75)])
    m=pad(s,'SpineBase','下中梁 · 6 mm',6)
    m=fuse('LowerWithClip','下中梁与线卡',m,recovered(None,'LowerClip'))
    done(m,'04_Lower_spine','04  下中梁 · ITX / PCIe',core,rim,1)
    t=sketch('UpperSpineSketch','上中梁 · 电源座与榫齿',(0,58,0),rot)
    upper=[(173.7,135.1),(173.7,113.1),(179.7,113.1),(179.7,50.1),(129.6,50.1),
           (129.6,0),(111.7,0),(111.7,13.1),(92.7,13.1),(92.7,0),(73.7,0),(73.7,13.1),
           (54.7,13.1),(54.7,0),(35.7,0),(35.7,13.1),(16.7,13.1),(16.7,0),
           (.1,0),(.1,113.1),(6.1,113.1),(6.1,135.1)]
    poly(t,[(round(189.9-u,4),round(211+v,4)) for u,v in upper])
    bores(t,[(x,217.5,1.8) for x in (70,107.2,144.4)]+[(41.72,342.96,1.8),(151.72,342.96,1.8)])
    m=pad(t,'SpineTop','上中梁 · 6 mm',6)
    ledge=box('CableShelf','扎带托台',(15.1,57,263),(145,13,3))
    holes=sketch('TieHoles','扎带孔',(0,0,262))
    bores(holes,[(x,66,1.75) for x in (25.13,65.05,112.85,155.13)])
    ledge=cut('ShelfDrilled','扎带托台开孔',ledge,pad(holes,'Ties','理线孔',5))
    web=sketch('Gusset','理线台下肋',(61,0,0),App.Rotation(V(1,1,1),120))
    poly(web,[(57.8,259),(58,259),(62.1,263.1),(57.8,263.1)])
    rib=pad(web,'Stiffener','托台肋',99)
    clips=[recovered(None,'UpperClip%d'%i) for i in range(1,5)]
    clips[0].Placement=App.Placement(V(0,-.3,0),App.Rotation())
    clips[2].Placement=App.Placement(V(-.3,0,0),App.Rotation())
    m=fuse('WithShelf','理线台与四个卡扣',m,ledge,rib,*clips)
    done(m,'05_Upper_spine','05  上中梁 · 线架',core,rim,15)
    done(recovered(12),'06_PSU_floor','06  电源下托 · SFX',core,orange,12)
    done(recovered(14),'07_PSU_cap','07  电源上压板 · SFX',core,orange,14)
def case_parts():
    done(housing(19),'08_Lower_V6','08  下壳 · I/O V6',body,shell,19)
    done(housing(3),'09_Upper_screen','09  上壳 · TURZX',body,shell,3)
    done(recovered(6),'10_IO_A','10  前置 I/O · A',body,dark,6)
    done(recovered(7),'11_IO_B','11  前置 I/O · B',body,dark,7)
    done(recovered(8),'12_Shield','12  线缆护板',body,plate,8)
    done(recovered(18),'13_Plug','13  屏幕槽塞 · TURZX',body,rim,18)
    done(housing(20),'A1_Lower_V2','A1  下壳 · I/O v2',options,shell,20,False)
    done(housing(9),'A2_Upper_plain','A2  上壳 · 无屏',options,shell,9,False)
    done(recovered(5),'P0_Cap','19  16-pin 转接头装饰盖',body,orange,5)
def guide(screen):
    i=4 if screen else 21
    o=recovered(i)
    if screen:
        # 0.6 mm overlap along the TURZX slot in the released files. Locally relieve
        # only the thin trailing edge of the air guide. Preserve both end fasteners.
        p=box('GlassClearance','屏幕背侧间隙',(143.7,7,237.25),(11,6.1,87.6))
        q=box('SlotEndClearance','屏幕顶边间隙',(140.5,7,324.85),(14,11.65,24))
        o=cut('AirGuidePocket','TURZX 槽让位',o,p)
        o=cut('GuideTipPocket','TURZX 顶端让位',o,q)
    return o
# Eight shell inserts, two guide anchors. The screen build omits the starred
# fastener at (148,13). The optional clear hole remains in both top frames.
BOLTS=[(10,59),(10,110),(22,140),(160,140),(190,105),(190,35),(160,10),(124.49,11.75)]
GUIDE=[(148,13),(130,47)]
def horizontal_edges(shape,z):
    return [e for e in shape.Edges if abs(e.BoundBox.ZMin-z)<.0001 and abs(e.BoundBox.ZMax-z)<.0001]
def top_plate():
    # Nominal planes: deck 0..4, magnetic shoulders 7.8 and outer rim 12.
    outer=rounded(0,0,0,200,150,12,15)
    outer=outer.makeFillet(4.5,horizontal_edges(outer,12))
    outer=outer.makeChamfer(1,horizontal_edges(outer,0))
    shell0=feature('TopBlank','顶框 · R15 / R4.5 / C1',outer)
    pocket=rounded(7,7,4,186,136,12,9)
    shell1=outer.cut(pocket)
    inside=[e for e in horizontal_edges(shell1,12) if abs(e.Length-168)<.01 or abs(e.Length-118)<.01 or abs(e.Length-9*math.pi/2)<.01]
    if inside:shell1=shell1.makeChamfer(1,inside)
    shell0.Shape=shell1;shell0.Label='顶框壳体 · 7 mm 包边 / 4 mm 底'
    bosses=[]
    for x in (35,130.5):
        boss=Part.makeCone(14.5,12.5,2,V(x,75,4)).fuse(Part.makeCylinder(12.5,1.8,V(x,75,6)))
        bosses.append(feature('MagnetBoss','磁铁座 · Ø25',boss))
    plate0=fuse('Deck','顶框及磁铁台',shell0,*bosses)
    tools=[feature('PSUWindow','电源散热口 · 141 × 40 R10',rounded(29.5,90,-1,141,40,6,10)),
           feature('CableWindow','走线窗 · 35 × 40 R10',rounded(135.5,20,-1,35,40,6,10))]
    for x in (35,130.5):
        tools.append(cyl('MagnetSeat','磁铁沉孔 · Ø15',(x,75,6.397),7.5,4))
    s=sketch('CrownFastening','八处壳体与两处导风板通孔',(0,0,-1))
    bores(s,[(x,y,1.8) for x,y in BOLTS+GUIDE])
    tools.append(pad(s,'CrownDrill','顶框连接孔',6))
    for x in [48,76.5,105]:
        tools.append(cyl('TailMount','5070 Ti 卡尾孔',(x,'Fit.TopRowY',-1),'Fit.MountRadius',6))
    p=cut('TopFrame','顶框与卡尾定位',plate0,*tools)
    p.setExpression('Placement.Base.z','Fit.FrameLevel')
    return p

def lids():
    done(top_plate(),'16_Top_frame','16  顶框 · 顶端固定',crown,rim,16)
    lid=recovered(2)
    lid.setExpression('Placement.Base.z','Fit.FrameLevel + 11.8 mm')
    done(lid,'17_Lid_vent','17  磁吸通风盖',crown,shell,2)
    s=sketch('ScreenRim','网框 · 3 / 5 mm')
    poly(s,[(12,86.5),(188,86.5),(188,135.5),(12,135.5)])
    poly(s,[(15,91.5),(185,91.5),(185,130.5),(15,130.5)])
    m=pad(s,'MeshBlank','网框',1.5)
    t=sketch('MeshMagnets','六个磁铁槽',(0,0,1.197))
    bores(t,[(x,y,1.55) for x in (17.45,100,180.05) for y in (89.5,132.6)])
    fm=cut('MeshFrame','网框及沉孔',m,pad(t,'MeshPockets','Ø3.1',1))
    fm.setExpression('Placement.Base.z','Fit.FrameLevel + 8.6 mm')
    done(fm,'18_Mesh_frame','18  磁吸网框 · 网片见原 3MF',crown,plate,17)
    a=rounded(9.5,9.5,0,181,131,4,6.5)
    a=a.makeChamfer(1,horizontal_edges(a,4))
    closed=cut('SolidCover','封闭顶盖',feature('LidStock','R6.5 · C1',a),
               *[cyl('LidSeat','Ø15 磁铁沉孔',(x,75,-1),7.5,2.403) for x in [35,130.5]])
    ribs=sketch('LidGrooves','六道顶盖装饰槽',(8,0,0),App.Rotation(V(1,1,1),120))
    for j in range(6):
        y=125-6*j
        poly(ribs,[(y-1,3),(y+1,3),(y+2.6782,5),(y-2.6782,5)])
    closed=cut('ScoredLid','封闭顶盖 · 六槽',closed,pad(ribs,'SixGrooves','装饰槽',184))
    closed.setExpression('Placement.Base.z','Fit.FrameLevel + 7.8 mm')
    done(closed,'A4_Lid_solid','A4  无通风口顶盖',options,shell,13,False)
def envelope():
    # A non-printing clearance model. Published width includes the PCIe fingers.
    refs=[]
    def ref(obj,c,trans=45):
        refgroup.addObject(obj);color(obj,c);obj.ViewObject.Transparency=trans
        refs.append(obj);return obj
    ref(box('Shroud','显卡散热器包络 · 估算',('Fit.EdgeX',1,'Fit.PortPlane'),
            ('Fit.CardWidth - 13 mm','Fit.CardThickness','Fit.CardLength')),teal,68)
    ref(box('Fingers','PCIe 金手指区域 · 估算',(113,45.8,89),(13,1.6,86)),brass,30)
    for j,key in enumerate(['FirstSocket']):
        z='Fit.PortPlane + Fit.'+key+' - Fit.PlugWidth / 2'
        ref(box('OriginalPlug','16-pin · 位置参考',(-5.5,37,z),(5.5,30,'Fit.PlugWidth')),orange)
    blank=sketch('InfillOutline','原 3MF 网片边界 · 49 × 176 mm')
    poly(blank,[(12,86.5),(188,86.5),(188,135.5),(12,135.5)])
    bores(blank,[(x,y,1.55) for x in (17.45,100,180.05) for y in (89.5,132.6)])
    net=pad(blank,'InfillSheet','网片包络 · 打印用原 3MF',.6)
    net.setExpression('Placement.Base.z','Fit.FrameLevel + 10.2 mm')
    ref(net,plate,65)
    ref(box('PowerUnit','SFX 电源参考 · 100 × 63.5 × 125',(31.8,72,219),(100,63.5,125)),plate,65)
    return refs
def mesh_export(o,path):
    m=MeshPart.meshFromShape(Shape=o.Shape,LinearDeflection=.025,AngularDeflection=.12,Relative=False)
    m.write(str(path))
    return m.CountFacets
def make():
    global d,lower,core,crown,body,refgroup,options
    Gui.showMainWindow()
    d=App.newDocument(MODEL)
    settings()
    lower=group('Foot','01  |  底座与端板')
    core=group('Spine','02  |  中梁与电源')
    body=group('Shell','03  |  壳体与导风板')
    crown=group('Crown','04  |  顶框与上盖')
    options=group('Variants','05  |  替换件 · 单独切换')
    refgroup=group('Reference','06  |  装配校核体 · 不打印')
    foundation();spines();case_parts()
    done(guide(True),'14_Guide_screen','14  导风板 · TURZX',body,orange,4,True,True)
    done(guide(False),'A3_Guide_plain','A3  导风板 · 无屏',options,orange,21,False)
    lids()
    refs=envelope()
    log('recomputing')
    d.recompute()
    log('recomputed',len(d.Objects))
    errors=[]
    for o in d.Objects:
        if 'Invalid' in o.State:
            errors.append(o.Name);log('ERROR',o.Name,o.State,o.getStatusString())
    folder=WORK/MODEL
    folder.mkdir(exist_ok=True)
    rows=[]
    for o,key,active,changed in finished+[(r,'REF_'+r.Name,False,False) for r in refs]:
        if o.Shape.isNull():
            log('NULL',key);errors.append(key);continue
        s=o.Shape
        valid=s.isValid() and len(s.Solids)==1 and s.Solids[0].isClosed() and s.Volume>0
        if not valid:errors.append(key)
        bb=s.BoundBox
        bounds=[round(n,4) for n in (bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax)]
        log(key,o.Name,len(s.Solids),valid,round(s.Volume,2),bounds)
        nf=mesh_export(o,folder/(key+'.stl'))
        rows.append(dict(id=key,obj=o.Name,label=o.Label,active=active,changed=changed,solid_valid=valid,
          volume=round(s.Volume,4),bounds=bounds,facets=nf,source=getattr(o,'SourceSTL',None)))
    (folder/'parts.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False))
    assert not errors,errors
    # Store only the final features as visible, not tools, alternatives, or reference checks.
    shown=[o.Name for o,key,visible,_ in finished if visible]
    for o in d.Objects:
        if o.isDerivedFrom('Part::Feature') or o.TypeId=='Sketcher::SketchObject':
            o.Visibility=o.Name in shown
    options.Visibility=True
    for o in options.Group:o.Visibility=False
    refgroup.Visibility=False
    d.recompute()
    v=Gui.getDocument(d.Name).activeView()
    v.setCameraOrientation(App.Rotation(V(),V(0,0,1),V(-.68,-1,.48),'ZYX'))
    v.fitAll()
    path=WORK/(MODEL+'.FCStd')
    d.saveAs(str(path))
    log('saved',path,path.stat().st_size)
    return d
def run_in_dedicated_process():
    try:
        make()
    except BaseException:
        traceback.print_exc(file=LOG);LOG.flush();os._exit(1)
    os._exit(0)

if __name__=='__main__':
    run_in_dedicated_process()
