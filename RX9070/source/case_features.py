"""Construct the FF04 feature tree in memory for chassis.py."""
import FreeCAD as App, FreeCADGui as Gui, Part, Sketcher, PartDesign
import json, math
from ff04_paths import ORIGINAL
from measurements import SHELL_MARGIN

V=App.Vector
RX=True
ITX_HOLES=((20.15,197.10),(177.63,197.10),(177.63,65.02),(20.15,42.16))
MANIFEST=json.loads((ORIGINAL/'inventory.json').read_text())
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
    cfg=add('App::VarSet','Fit','00  |  显卡、机壳与前面板联动 · Fit  [mm]')
    a,b,c,e='01 GPU  显卡','02 Power  供电','03 Mount  固定','04 Derived  联动'
    param('CardLength',312 if RX else 304,'含公称外廓，I/O 端沿 +Z',a)
    param('CardWidth',130 if RX else 126,'沿 X 向左展开，126 mm 以下由设备安装面限定',a)
    param('CardThickness',50,'沿 Y 向风扇面展开，50 mm 以下由固定设备限定',a)
    param('PortPlane',43.5 if RX else 44,'显卡外廓起点到机箱底面的距离',e,'43.5 mm' if RX else '44 mm')
    param('TailGap',1.5 if RX else 0.,'卡尾至顶框的装配余量',a)
    param('FrameLevel',357 if RX else 348,'顶框下表面 Z',e,'PortPlane + CardLength + TailGap')
    param('EdgeX',-4 if RX else 0,'左侧显卡外缘，金手指基准 X=126',e,'126 mm - CardWidth')
    param('FanY',1,'显卡风扇面 · 背面固定在 Y=51',e,'51 mm - CardThickness')
    param('LeftX',-4,'外壳左侧界限，固定安装件所需最小宽度 200',e,'min(0 mm; EdgeX)')
    param('FrontY',0,'外壳前面、屏幕与前置 I/O 共用的 Y 基准，保留 1 mm 风扇面退距',e,'min(0 mm; FanY - 1 mm)')
    param('CaseWidth',204,'机壳总宽 · X，右侧固定',e,'200 mm - LeftX')
    param('CaseDepth',150,'机壳总深 · Y，背面固定',e,'150 mm - FrontY')
    param('CaseHeight',369,'机壳总高 · Z，不含外露接头',e,'FrameLevel + 12 mm')
    param('FirstSocket',187 if RX else 203,'从显卡 I/O 端面到靠近该端的插座中心，沿 Z',b)
    param('PlugWidth',18.5 if RX else 21,'单只插头沿卡长方向的外宽，含凸缘',b)
    param('SocketY',41,'插座沿卡厚方向的中心，按原机壳坐标计，显卡背面 Y=51',b)
    param('MountRadius',1.8 if RX else 1.75,'显卡螺钉净孔半径',c)
    param('OutsideA',38 if RX else 25,'靠风扇一排，第一个固定孔全局 X',c)
    param('OutsideB',80.5 if RX else 88,'靠风扇一排，第二个固定孔全局 X',c)
    param('OutsideY',15.4 if RX else 20,'靠风扇一排，全局 Y',c)
    param('InnerY',34,'靠近视频接口的四孔行，全局 Y',c)
    param('TopRowY',39.5,'卡尾固定孔行，全局 Y；需实测',c)
    if RX:
        param('SecondSocket',206.5,'从同一端面到另一只插座中心',b)
        param('EndMargin',SHELL_MARGIN,'双弯头上下两端及背板侧的开口余量',b)
        param('ReturnY',74.5,'侧壁开口的后缘 Y，向背板后回折',b)
        param('Reach',60.65,'中梁让位终点 X，保留交错齿',b)
        param('Lift',9,'新增顶框高度',e,'FrameLevel - 348 mm')
        param('StartZ',216.25,'共用窗口靠下的边界',e,'PortPlane + FirstSocket - PlugWidth / 2 - EndMargin')
        param('EndZ',264.25,'共用窗口靠上的边界',e,'PortPlane + SecondSocket + PlugWidth / 2 + EndMargin')
        param('Span',48,'共用窗口沿卡长方向的净尺寸',e,'EndZ - StartZ')
        # Preserve the deeper internal cable route and the opening into the GPU plenum.
        param('SpineStartZ',194.95,'中梁走线下界',e,'min(194.95 mm; StartZ)')
        param('SpineEndZ',271,'中梁走线上界，接第三扇贯穿窗',e,'max(271 mm; EndZ)')
        param('Pitch',19.5,'两接头中心距',e,'SecondSocket - FirstSocket')
    param('Skin',4,'左右侧板与背板壁厚，建议 3.5 至 5 mm','05 Case  壳体')
    param('Bore',1.8,'壳体嵌件孔半径','05 Case  壳体')
    param('CornerR',15,'外壳三处主圆角半径，建议 13 至 15 mm','05 Case  壳体')
    param('ScreenW',51,'屏幕可视宽度 X','06 Screen  屏幕')
    param('ScreenH',75,'屏幕可视高度 Z','06 Screen  屏幕')
    d.recompute()
def color(o,rgb):
    o.ViewObject.ShapeColor=rgb
    o.ViewObject.DisplayMode='Flat Lines'
    o.ViewObject.LineWidth=1.
    o.ViewObject.LineColor=(.067,.085,.106)
    o.ViewObject.Deviation=.08
    o.ViewObject.AngularDeflection=6.
    return o
def done(o,key,label,g,rgb,src=None,active=True,changed=False):
    o.Label=label
    for k,v in [('PartID',key),('SourceSTL',MANIFEST[src]['file'] if src is not None else 'RX 9070'),('BuildSet','Main' if active else 'Option')]:
        o.addProperty('App::PropertyString',k,'FF04')
        setattr(o,k,v)
    g.addObject(o)
    color(o,rgb)
    o.Visibility=active
    finished.append((o,key,active,changed))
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
def pill(key,label,x,y,z,r,travel,axis='x',h=6):
    # A travelling capsule, centred on the datum, with a fully dimensioned sketch.
    s=sketch(key+'Sketch',label+' · 轮廓')
    t=travel/2
    slot(s,(-t,0),(t,0),r,True)
    s.addConstraint([Sketcher.Constraint('DistanceX',1,3,t),Sketcher.Constraint('DistanceX',3,3,-t),
                     Sketcher.Constraint('DistanceY',1,3,0.),Sketcher.Constraint('DistanceY',3,3,0.),
                     Sketcher.Constraint('Radius',1,r),Sketcher.Constraint('Equal',1,3)])
    s.setExpression('Constraints[8]','Fit.MountRadius')
    if axis=='y':s.Placement=App.Placement(V(),App.Rotation(V(0,0,1),90))
    at(s,x,y,z)
    return pad(s,key,label,h)

def win(key,label,spine=False):
    if spine:
        return box(key,label,('Fit.LeftX - 26 mm',23,'Fit.SpineStartZ'),
                   ('Fit.Reach + 26 mm - Fit.LeftX','max(73 mm; Fit.ReturnY) - 23 mm',
                    'Fit.SpineEndZ + 3 mm - Fit.SpineStartZ'))
    # The shell already ends at Y=52 next to the GPU. Only notch the return leg.
    return box(key,label,('Fit.LeftX - 2 mm',51,'Fit.StartZ'),
               ('19 mm - Fit.LeftX','Fit.ReturnY - 51 mm','Fit.Span'))

# Orthogonal sketch planes in case coordinates. Positive extrusions run along
# +Z (xy), -Y (xz) and +X (yz), so yz and xz profiles read as front/side views.
def plane(key,label,ax,pos):
    origin,rot={'z':((0,0,pos),App.Rotation()),'y':((0,pos,0),App.Rotation(V(1,0,0),90)),
                'x':((pos,0,0),App.Rotation(V(1,1,1),120))}[ax]
    return sketch(key+'Profile',label+' · 草图',origin,rot)
def loop(sk,pts):
    # Each point is an end point, or (mid X,mid Y,end X,end Y) for a true arc.
    prev=point(*pts[-1][-2:]);curves=[];starts=[]
    for coords in pts:
        q=point(*coords[-2:])
        if (prev-q).Length<.00001:continue
        starts.append(2 if len(coords)==4 and (point(*coords[:2])-prev).cross(q-prev).z<0 else 1)
        curves.append(Part.LineSegment(prev,q) if len(coords)==2 else Part.Arc(prev,point(*coords[:2]),q))
        prev=q
    ids=sk.addGeometry(curves,False)
    sk.addConstraint([Sketcher.Constraint('Coincident',i,3-a,j,b) for i,j,a,b in zip(ids,ids[1:]+ids[:1],starts,starts[1:]+starts[:1])])
    return ids
def profile(key,label,ax,pos,depth,*loops):
    sk=plane(key,label,ax,pos)
    for pts in loops:loop(sk,pts)
    return pad(sk,key,label,depth)
def round_rect(x,y,w,h,r):
    t=r*(1-2**-.5);u=x+w;v=y+h
    return [(x+r,y),(u-r,y),(u-t,y+t,u,y+r),(u,v-r),(u-t,v-t,u-r,v),
            (x+r,v),(x+t,v-t,x,v-r),(x,y+r),(x+t,y+t,x+r,y)]
def rect(x,y,w,h):
    return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def drilled(key,label,ax,pos,depth,holes,drive_radius=False):
    s=plane(key,label,ax,pos)
    bores(s,holes)
    if drive_radius:
        for j in range(len(holes)):s.setExpression('Constraints[%d]'%(3*j+2),'Fit.Bore')
    return pad(s,key,label,depth)
def pocket(body,key,label,p,size):
    return cut(key,label,body,box(key+'Blank',label+' · 刀具',p,size))
def driven_profile(key,title,z,height,pts,move_x,move_y,radii=None,holes=(),*,axis='z',y_shift='Fit.FrontY'):
    """Move selected profile vertices in the chassis coordinate system.
    Constrain circular centres, radii and radial endpoints, not tessellated edges.
    The inner fasteners and fixed ends have no dependency on the outer envelope.
    """
    s=plane(key,title,axis,z)
    ids=loop(s,pts)
    assert len(ids)==len(pts) and pts[0][-2:]!=pts[-1][-2:],key
    def constrain(g,p,k,val,formula=None):
        q=s.addConstraint(Sketcher.Constraint(k,g,p,float(val)))
        if formula is not None:s.setExpression('Constraints[%d]'%q,formula)
    def delta(u,enabled,basis):
        return ('%.8f mm + %s'%(u,basis)) if enabled else None
    for j,(g,pt) in enumerate(zip(ids,pts)):
        if len(pt)==4:
            c=s.getPoint(g,3)
            x,y=round(c.x,5),round(c.y,5)
            rad=round((s.getPoint(g,1)-c).Length,5)
            dx=delta(x,j in move_x,'Fit.LeftX')
            dy=delta(y,j in move_y,y_shift)
            if radii and j in radii:
                rx,ry=radii[j]
                dx=(dx or '%g mm'%x)+(' + ' if rx>0 else ' - ')+'(Fit.CornerR - 15 mm)'
                dy=(dy or '%g mm'%y)+(' + ' if ry>0 else ' - ')+'(Fit.CornerR - 15 mm)'
            constrain(g,3,'DistanceX',x,dx)
            constrain(g,3,'DistanceY',y,dy)
            q=s.addConstraint(Sketcher.Constraint('Radius',g,rad))
            if radii and j in radii:s.setExpression('Constraints[%d]'%q,'Fit.CornerR' if rad==15 else 'Fit.CornerR - 1 mm')
            for end in (1,2):
                v=s.getPoint(g,end)
                assert min(abs(c.x-v.x),abs(c.y-v.y))<.001,(key,j,v,c)
                s.addConstraint(Sketcher.Constraint('Vertical' if abs(c.x-v.x)<.01 else 'Horizontal',g,3,g,end))
        elif len(pts[(j+1)%len(pts)])==2:
            # A line ending at an arc is already controlled by the radial constraints.
            x,y=pt
            constrain(g,2,'DistanceX',x,delta(x,j in move_x,'Fit.LeftX'))
            constrain(g,2,'DistanceY',y,delta(y,j in move_y,y_shift))
    if holes:bores(s,holes)
    return pad(s,key,title,height)

def plan_round(key,title,z,height,x,y,w,h,r):
    # Keep right and rear datum faces in place. Width and depth grow to -X and -Y.
    pts=round_rect(x,y,w,h,r)[1:]
    return driven_profile(key,title,z,height,pts,{5,7},{1,7})

def shell_outline(top):
    z,h=(209,139) if top else (44,165)
    xy=[(0,52),(0,135),(4.393398282,145.606601718,15,150),
        (111.1,150),(112.6,148.5),(118.4,148.5),(119.9,150),(185,150),
        (195.606601718,145.606601718,200,135),(200,15),(195.606601718,4.393398282,185,0),
        (121,0),(118.878679656,.878679656,118,3),(118,14.5),
        (118.732233047,16.267766953,120.5,17),(125.5,17),(127.267766953,16.267766953,128,14.5),
        (128,10),(190,10),(190,140),(10,140),(10,52)]
    return driven_profile('Wall','上下壳 · 外轮廓与接缝边',z,h,xy,{0,2},{10,12},
                          {2:(1,-1),8:(-1,-1),10:(-1,1)})

def vent_pattern(parent,ax,columns,key,label):
    # Slotted vents with the small flat at each end preserved. One sketch for each bank.
    tools=[]
    for n,(centres,ranges) in enumerate(columns):
        s=plane(key+'Row',label+' · 第 %d 组'%(n+1),ax,-1 if ax=='x' else 151)
        if ax=='x':s.setExpression('Placement.Base.x','Fit.LeftX - 1 mm')
        for x in centres:
            for a,b in ranges:loop(s,round_rect(x-3,a,6,b-a,2))
        tools.append(pad(s,key+'Row',label+' · 第 %d 组'%(n+1),'202 mm - Fit.LeftX' if ax=='x' and key=='BottomSides' else 9))
    return cut(key,label,parent,*tools)
# Identical coordinates on the top and bottom of the split enclosure.
JOIN=[(7,77),(7,103.8),(7,130),(20,143),(62,143),(108,143),
      (170,143),(134,7),(180,7),(193,20),(193,59.2),(193,96.8),(193,130)]
FEET=[(5,65),(5,130),(24,145),(175,5),(176,145),(195,30),(195,120)]
KEYS=[(4,67,4,6),(8,142,4,3),(4,108,4,10),(192,35,4,10),(192,104,4,10),(80,142,10,4),(148,142,10,4),(155,4,10,4)]
TABS=[(4,80.7,6,19.1),(190,69.2,6,20.6),(29,140,21.3,6),(118.5,140,20.6,6)]
PIN=[(7,87.5),(193,79.5),(37,143),(128.8,143)]
def holes_z(key,title,z,depth,pts,r=1.8,driven=True):
    return drilled(key,title,'z',z,depth,[(x,y,r) for x,y in pts],driven)
def panel_pockets(wall,top):
    # Native rectangular tools keep Skin directly editable. Clear the corner
    # posts and preserve a straight land for the press-in inserts.
    z=214 if top else 54
    h=108 if top else 144
    hback=h+10 if top else h
    tools=[box('SideWall','左侧内腔',('Fit.LeftX + Fit.Skin',62,z),('12 mm - Fit.Skin - Fit.LeftX',73,h)),
           box('RightWall','右侧内腔',(188,15,z),('12 mm - Fit.Skin',120,h)),
           box('BackWall','背面内腔',(15,138,z),(170,'12 mm - Fit.Skin',hback))]
    wall=cut('ThinWalls','三面铣空 · 壁厚 Skin',wall,*tools)
    # 45 degree support ramps below the ledges. They follow the wall-thickness setting.
    def ramp(key,title,axis,base,depth,pts,coord,expr):
        s=plane(key,title,axis,base)
        indices=loop(s,pts)
        j=indices[1]
        atidx=s.addConstraint(Sketcher.Constraint('DistanceX',j,1,float(coord)))
        s.setExpression('Constraints[%d]'%atidx,expr)
        return pad(s,key,title,depth)
    h=z+h;rear=z+hback
    wall=cut('ChamferPockets','内沿斜撑',wall,
     ramp('LeftSlope','左侧承托斜面','y',135,73,[(4,h),(10,h),(10,h+6)],4,'Fit.LeftX + Fit.Skin'),
     ramp('RightSlope','右侧承托斜面','y',135,120,[(196,h),(190,h),(190,h+6)],196,'200 mm - Fit.Skin'),
     ramp('BackSlope','背面承托斜面','x',15,170,[(146,rear),(140,rear),(140,rear+6)],146,'150 mm - Fit.Skin'))
    # Edge rebate at the plane where the foot and the crown meet the shell.
    a,b=(344,349) if top else (43,48)
    rim_cut=driven_profile('PerimeterStep','端面缩边',a,b-a,
       [(1,52),(1,135),(5.1005051,144.8994949,15,149),(185,149),(194.8994949,144.8994949,199,135),
       (199,15),(194.8994949,5.1005051,185,1),(116,1),(116,-3),(202,-3),(202,153),(-3,153),(-3,52)],
       {0,2,11,12},{6,7,8,9},{2:(1,-1),4:(-1,-1),6:(-1,1)})
    wall=cut('SteppedEnds','端部止口 · 1 mm',wall,rim_cut)
    # Retain the fixed front ledges and fasteners at the base, the split and the crown.
    # Cut from the inside to leave 10 mm of stock for the translating face and its ribs.
    low,high=(214.2,325.1) if top else (51.9,204)
    return cut('PanelCore','前面板内腔 · 保留接缝及螺柱座',wall,
               box('PanelVoid','前面板背部让位',(128,'Fit.FrontY + 10 mm',low),
                   (62,'12 mm - (Fit.FrontY + 10 mm)',high-low)))

def at_front(feature):
    """Move each sketch or primitive in its local Y offset from the common facade.
    Motion is applied at the leaf only, so all Boolean results remain in case coordinates.
    """
    offset=feature.Placement.Base.y
    feature.setExpression('Placement.Base.y','Fit.FrontY + (%.8f mm)'%offset)
    return feature
def front_profile(*args):
    tool=profile(*args)
    at_front(tool.Base)
    return tool
def front_drilled(*args):
    tool=drilled(*args)
    at_front(tool.Base)
    return tool
def front_box(*args):
    return at_front(box(*args))
def front_pocket(body,key,label,p,size):
    return cut(key,label,body,front_box(key+'Blank',label+' · 刀具',p,size))

def lower_wall(wall,is_v2):
    # Both lower shells carry the same translating I/O bosses and connector recess.
    wall=cut('FrontRecess','前壁两槽 · 保留中筋',wall,
       *[front_profile('FrontRib','侧筋斜面','x',x,w,[(4,54),(12,54),(12,206),(4,198)]) for x,w in [(131,13),(153,32)]])
    wall=cut('PilotNotch','前置模块座 · 下缘',wall,front_box('LowerLip','底边让位',(158.95,4,51.9),(20.1,7,3)))
    wall=cut('SignalStrip','前置装饰长窗',wall,front_profile('WindowFront','灯带圆角窗','y',5,6,round_rect(136,64,8,135,3)))
    # Recess around the IO, with two mounting bosses and independent through holes.
    bosses=[front_drilled('IOBoss','前置柱座外径','y',8,4.5,[(168.8,z,4.5) for z in (59.1,164.4)])]
    for z in [59.1,164.4]:
        cone=add('Part::Cone','PostShoulder','前置柱座 · 锥面')
        cone.Radius1=6.5;cone.Radius2=4.5;cone.Height=2
        cone.Placement=App.Placement(V(168.8,4,z),App.Rotation(V(1,0,0),-90))
        bosses.append(at_front(cone))
    wall=fuse('BossWall','前置面板 · 两个柱座',wall,*bosses)
    wall=cut('IOInsert','前置组件固定孔',wall,front_drilled('IOFasten','前置两盲孔','y',8.5,4.5,[(168.8,z,1.8) for z in (59.1,164.4)],True))
    wall=cut('ShallowIO','前面板 · 凹台',wall,front_profile('IOTrim','面板轮廓','y',1.1 if is_v2 else 1,2.5,round_rect(160.8,64,16,88,2.5)))
    wall=cut('JackCuts','电源按钮与两个接口',wall,
        front_drilled('PowerKey','开关 Ø12.2','y',5,6,[(168.88,80.9,6.1)]),
        front_profile('USB','接口窗口','y',5,6,round_rect(165.95,102.86,5.2,12.71,1.85),round_rect(166.07,137.86,5.1,12.38,2.45)))
    wall=front_pocket(wall,'USBRelief','接插件内侧让位',(164.74,3.03,101.81),(7.61,2,14.96))
    if is_v2:
        wall=cut('ThinRear','V2 · 背板局部减薄',wall,profile('V2Pocket','背板内沉','x',29,140,
                 [(139,43),(147,43),(147,178.6),(146,185),(139,185)]))
    sideA=[(75.14,86),(91.04,118.03),(123.31,150.30),(155.57,182.56),(187.84,198.7)]
    sideB=[(75.15,102.12),(107.17,134.16),(139.44,166.43),(171.71,198.7)]
    wall=vent_pattern(wall,'x',[([104.96,126.96],sideA),([115.96],sideB)],'BottomSides','下壳 · 两侧通风孔')
    rearA=[(75.15,86),(91.29,118.28),(123.58,150.57),(155.86,182.85),(188.15,199)]
    rearB=[(75.15,102.14),(107.43,134.42),(139.72,166.71),(172.01,199)]
    wall=vent_pattern(wall,'y',[([36.1,58.1,80.1,102.1],rearA),([47.1,69.1,91.1],rearB),
                              ([139.9,161.9],rearA),([128.9,150.9,172.9],rearB)],'BackVents','下壳 · 背板通风孔')
    # Two independent rows of tabs and blind holes.
    teeth=[rect(x+.08,y+.08,w-.16,h-.16) for x,y,w,h in KEYS]
    teeth+=[rect(4.08,80.8,5.92,18.9),rect(190,69.3,5.92,20.4),rect(29.3,140,20.7,5.8),rect(118.8,140,20,5.8)]
    wall=fuse('Tongues','下壳 · 接缝定位榫',wall,profile('Keys','十二处定位榫','z',208.9,5.1,*teeth))
    wall=cut('BottomHoles','底座与上壳安装孔',wall,
        holes_z('LowerHoles','底座连接孔',43,7,FEET+[(123,13.75)]),
        holes_z('UpperHoles','接缝安装孔',204,6,JOIN),
        holes_z('DowelHoles','电源托架定位孔',209,6,PIN),
        drilled('ShieldScrews','护板螺钉盲孔','x',189,6.5,[(97.51,48.97,1.8),(91.23,206.36,1.8)]))
    return wall
def grille(key, label, axis, pos, depth, rows, width=6):
    sketch=plane(key+'Sketch',label,axis,pos)
    for u,start,stop in rows:
        loop(sketch,round_rect(u-width/2,start,width,stop-start,2))
    return pad(sketch,key,label,depth)


def rear_grille():
    # Match the lower shell's two banks, including its stagger and centre
    # reveal. Two more columns on the GPU side cover the end of the window.
    short_ends=[(235.5,248.91),(253.51,281.20),(285.80,313.49),(318.09,331.5)]
    long_ends=[(235.5,265.05),(269.65,297.35),(301.95,331.5)]
    def columns(start,count,short_first):
        return [(round(start+11*i,1),a,b) for i in range(count)
                for a,b in (short_ends if (i%2==0)==short_first else long_ends)]
    # Keep the two tools independently editable. Both cover the full height.
    gpu=columns(14.1,6,True)
    intake=columns(80.1,3,True)+columns(128.9,5,False)
    return gpu,intake


def upper_vents(wall):
    gpu,intake=rear_grille()
    exhaust=[]
    for i in range(5):
        # Align the +X exhaust columns with the lower side grille.
        y=82.96+11*i
        spans=([(220.1,246.59),(251.87,278.86),(284.14,298)] if i%2 else
               [(220.1,230.46),(235.74,262.73),(268.01,295)])
        exhaust.extend((y,a,b) for a,b in spans)
    # An extra 0.4 mm per side maintains intake area at the wider pitch.
    fan=grille('SFXIntake','背面矩形格栅 · SFX 进风','y',151,16,intake,6.8)
    vent=grille('GPUExhaust','背面矩形格栅 · 显卡排风','y',151,16,gpu,6.8)
    side=grille('ACExhaust','交流口侧 · 电源排风','x',182,20,exhaust)
    # The +X shoulder normally narrows to 15 mm at the C13 plug.
    # Leave the upper insert seats (Z >= 335) and outer skin intact.
    pocket=profile('ACPlugPocket','低矮 C13 弯头内沉','x',183.8,
                      '16.2 mm - Fit.Skin',round_rect(77,300,50,32.5,3))
    return cut('OutsideAir','上壳 · 电源进排风和显卡贯穿孔',
                     wall,fan,vent,side,pocket)

def upper_wall(wall,screen):
    wall=cut('PanelSlots','上壳 · 接缝榫槽',wall,
        profile('Mortises','十二处定位榫槽','z',208.9,5.3,*[rect(x,y,w,h) for x,y,w,h in KEYS+TABS]))
    # Front frame below the crown, with provision for the removable TURZX insert.
    if screen:
        wall=cut('ShortRibs','屏幕下沿 · 斜撑',wall,
            *[front_profile('LowerRib','屏幕下沿加强筋','x',x,w,[(4,214),(11,214),(11,238.5),(4,233)]) for x,w in [(131,13),(153,32)]])
        wall=fuse('DisplayStock','屏幕框及后挡边',wall,
            front_profile('ScreenSeat','屏幕承托','x',128,62,[(8,236),(8,333),(12,333),(12,239.25)]),
            front_box('ScreenBar','槽口左筋',(127,9,239.5),(9,5,88.5)),front_box('ScreenLatch','槽口中筋',(144,9,242.5),(9,3.7,85.5)))
        wall=front_pocket(wall,'ScreenLead','屏幕下部 · 引线槽',(151.45,2.3,214),(11.5,8.5,25.65))
        wall=front_pocket(wall,'PanelSlot','屏幕插入槽 · 侧向开口',(117,2.3,239.64),(67.8,8.5,85))
        sw=front_box('DisplayClear','可视开口尺寸',('157.41 mm - Fit.ScreenW / 2',-1,'285.7 mm - Fit.ScreenH / 2'),('Fit.ScreenW',4,'Fit.ScreenH'))
        wall=cut('DisplayWindow','屏幕可视开口',wall,sw)
        wall=cut('RearRelief','屏幕后腔与排线口',wall,front_box('ScreenCut','排线',(153,10.7,244.43),(26.86,3,76.17)),
                 front_box('FrameCut','内侧窗口',(136,10.7,244.43),(8,5,80.21)),
                 front_profile('ShortFront','短灯窗','y',6,7,round_rect(135.9,214.9,8.2,24.35,2.6)))
        # Stationary support at the top of the opening, aligned with the air guide.
        wall=fuse('ScreenBoss','屏幕上固定边',wall,box('FrameBridge','顶框与导风板支承',(141.39,9.9,325.1),(11.61,8.4,22.9)))
    else:
        wall=cut('TallRibs','无屏前壁内侧',wall,*[front_profile('UpperRib','无屏加强筋','x',x,w,[(4,214),(11,214),(11,326),(4,320)]) for x,w in [(131,13),(153,32)]])
        wall=cut('LongFront','无屏版长灯窗',wall,front_profile('TallWindow','长灯窗','y',13,14,round_rect(136,218,8,110,3)))
    # Transition to the 15 mm ledge. Clearance pockets receive the upper SFX plate.
    wall=fuse('CrownSupport','顶框承托斜面',wall,
        profile('LeftLand','左承托','y',140,88,[(9,328),(10,328),(15,333),(15,348),(9,348)]),
        profile('RightLand','右承托','y',140,130,[(191,328),(190,328),(185,333),(185,348),(191,348)]),
        profile('FrontLand','前承托','x',120.5,69.5,[(9,326),(10,326),(17,333),(17,348),(9,348)]),
        profile('RearFlange','背板顶边','z',338,10,[(13,135),(27,135),(28.2,136.2),(28.2,141),(13,141)]),
        profile('RearPad','背板加强','z',338,10,[(149,141),(155,135),(165,135),(171,141)]))
    wall=fuse('BackRamps','顶框螺柱下斜撑',wall,
           *[profile('PostRamp','背板承台','x',x,w,[(146,327),(146,339),(135,339),(135,338)]) for x,w in [(15,12),(155,10)]])
    wall=cut('PowerSeat','电源上托 · 四处安装台阶',wall,
        profile('TrayPockets','支架避让','z',340,10,rect(4.8,66.3,11,18.1),rect(4.8,115.8,11,15.6),rect(184.2,68.8,11,15.6),rect(184.2,115.8,11,15.6)))
    # Move only the lower pair of R4.9 arcs. Keep the crown end at Z=333.25
    # and at least 5 mm of uninterrupted skin above the power opening.
    left_window=driven_profile('LeftReturn','左侧理线窗',-1,'18 mm - Fit.LeftX',
        round_rect(63.95,270,10.3,63.25,4.9)[1:],set(),{1,7},axis='x',
        y_shift='max(0 mm; Fit.EndZ + 5 mm - 270 mm)')
    left_window.Base.setExpression('Placement.Base.x','Fit.LeftX - 1 mm')
    wall=cut('SideTunnels','两侧束线窗',wall,left_window,
        profile('RightReturn','右侧理线窗','x',184,18,round_rect(64,243,10,90,4.95)))
    wall=vent_pattern(wall,'x',[([104.96,126.96],[(220.1,247.09),(252.37,279.36),(284.64,311.63)]),
                      ([115.96],[(220.1,230.9),(236.24,263.23),(268.51,295.50),(300.77,311.62)])],'TopSide','上壳 · 左侧通风孔')
    top_holes=BOLTS+([] if screen else [(148,13)])
    wall=cut('TopHoles','顶框、接缝和支架安装孔',wall,
        holes_z('JoinInserts','接缝嵌件',208,6,JOIN),
        holes_z('FrameInserts','顶框嵌件',343,6,top_holes),
        holes_z('SFXInserts','上托嵌件',335,5.5,[(10,75.1),(10,124),(190,77),(190,123.1)]))
    return upper_vents(wall)
def panels(i):
    top=i in (3,9)
    wall=panel_pockets(shell_outline(top),top)
    return upper_wall(wall,i==3) if top else lower_wall(wall,i==20)
def edge_detail(body,key,title,z,size,kind='Chamfer'):
    # Part::Chamfer and Part::Fillet remain native, double-clickable features.
    d.recompute()
    nums=[j for j,e in enumerate(body.Shape.Edges,1) if abs(e.BoundBox.ZMin-z)<1e-4 and abs(e.BoundBox.ZMax-z)<1e-4]
    t=add('Part::'+kind,key,title)
    t.Base=body;t.Edges=[(j,size,size) for j in nums];hide(body)
    return t
def foot():
    body=plan_round('BaseSlab','底座 · 四角 R15',0,44,0,0,200,150,15)
    body=edge_detail(body,'TopBevel','上沿倒角 1',44,1)
    body=edge_detail(body,'ToeRadius','底沿圆角 0.8',0,.8,'Fillet')
    body=pocket(body,'PlateSeat','端板支承面 Z40',(10,10,40),(180,130,6))
    body=pocket(body,'BoardSeat','主板托架支承面 Z32',(10,52,32),(180,88,10))
    body=cut('BaseVoid','底座 · 两个贯通腔',body,
        profile('SlotInner','视频和电源穿线腔','z',-1,42,rect(17,17,167,33)),
        profile('RearInner','主板 I/O 及线缆腔','z',-1,34,[(20,58),(190,58),(190,109),(180,109),(180,130),(20,130)]))
    # Bridge under the centre fastening hole of the I/O plate.
    post=profile('Web','中间螺钉台 · 斜撑','x',113,14,[(16,32),(42,32),(50.5,20.95),(50.5,40),(16,40)])
    body=fuse('FootWeb','中螺柱与底座',body,post)
    body=cut('CableEntries','前后 R5 过线窗',body,
         profile('FrontPort','前过线窗','y',18,'19 mm - Fit.FrontY',round_rect(30,12,140,20,5)),
         profile('BackPort','后过线窗','y',151,22,round_rect(30,12,140,20,5)))
    body=pocket(body,'BackRebate','托架下方沉台',(30,129.8,20),(140,10.2,13))
    arch=profile('SideArch','侧出口 · R8','x',-1,'22 mm - Fit.LeftX',
             [(28,-2),(122,-2),(122,0),(120.585786,0.585786,120,2),(120,5),(117.656854,10.656854,112,13),(38,13),(32.343146,10.656854,30,5),(30,2),(29.414214,.585786,28,0)])
    arch.Base.setExpression('Placement.Base.x','Fit.LeftX - 1 mm')
    body=cut('ExitLeft','左侧出线与底部斜坡',body,arch)
    body=cut('Undertray','底座 · 减重和线缆空间',body,
        box('FrontCoreA','前沿内腔 A',(30,'Fit.FrontY + 6 mm',-1),(78,'1 mm - Fit.FrontY',39)),
        box('FrontCoreB','前沿内腔 B',(123,'Fit.FrontY + 6 mm',-1),(46,'1 mm - Fit.FrontY',39)),
        box('LeftCoreA','左沿内腔 A',('Fit.LeftX + 6 mm',33,-1),('1 mm - Fit.LeftX',25,27)),
        box('LeftCoreB','左沿内腔 B',('Fit.LeftX + 6 mm',72,-1),('1 mm - Fit.LeftX',47,27)))
    body=cut('CableRamp','横向走线斜面',body,profile('BottomGap','底座 · 横梁下口','y',59,10,
             [(18,-1),(171,-1),(160.74,13),(18,13)]))
    front=profile('FrontLine','底座 · 前分隔槽','z',32,13,
       [(110,-1),(121,-1),(121,0),(118.87868,.87868,118,3),(118,8),(113,8),(113,3),(112.12132,.87868,110,0)])
    front.Base.setExpression('Placement.Base.y','Fit.FrontY')
    body=cut('Stripes','底座 · 前后分隔槽',body,front,profile('BackLine','后分隔槽','z',32,13,
       [(110,151),(121,151),(121,150),(118.87868,149.12132,118,147),(118,145),(113,145),(113,147),(112.12132,149.12132,110,150)]))
    body=cut('MountBase','底座 · 七处沉孔',body,holes_z('CounterBore','螺钉头沉孔',-1,39,FEET,3.25,False))
    body=cut('DrillFoot','底座 · 壳体与托架安装孔',body,
             holes_z('CaseScrews','壳体连接',37.9,8,FEET),
             holes_z('ITXScrews','主板托架孔',18,14.5,[(15,73),(15,135),(185,115),(185,135)]),
             holes_z('PlateScrews','显卡端板安装孔',34,7,[(14,14),(14,42),(100,14),(120,42),(186,14),(187,42)]),
             holes_z('GuideScrews','导风板孔',31.9,9,[(123,13.75),(148,13)]))
    body=cut('SpineBores','中梁横向固定',body,drilled('SpineBore','中梁底部螺孔','y',52.3,5.3,[(x,36,1.8) for x in (13,120,187)]))
    return body
def ac_socket():
    plate=profile('ACPlate','电源端板','z',40,3.5,rect(126.1,10.1,63.8,41.8))
    flange=profile('InletBoss','电源座 · 外沿 R5','z',28.5,11.7,round_rect(127.3,17.3,56.4,32.4,5))
    body=fuse('PowerCollar','电源入口和法兰',plate,flange)
    body=cut('Receptacle','电源入口 · 两级让位',body,
          profile('SocketCut','八角沉台','z',31,13,[(137.5,22.4),(173,22.4),(181,30.4),(181,39),(173,47),(137.5,47),(129.5,39),(129.5,30.4)]))
    body=cut('ConnectorHole','电源口与两侧紧固孔',body,
          profile('C14Opening','插座口 · R4','z',28,3.25,round_rect(139.5,23.4,31.5,22.6,4)),
          holes_z('ACFixing','插座螺钉孔',28,3.1,[(135,34.5),(175.5,34.5)]),
          holes_z('ACFeet','底座与导风板孔',27,18,[(130,47),(148,13),(186,14),(187,42)]))
    return body
def supply(is_top):
    if not is_top:
        outline = [(63.7,58.2),(180,58.2),(180,69.5),(195.8,69.5),(195.8,89.5),
                (183.5,89.5),(173.5,99.5),(173.5,139.5),(138.8,139.5),
                (138.8,145.8),(118.8,145.8),(118.8,139.5),(50,139.5),
                (50,145.8),(29.3,145.8),(29.3,139.5),(11,139.5),(11,99.5),
                (4.2,99.5),(4.2,81),(11,81),(11,69.5),(63.7,69.5)]
        base=profile('PowerFloor','SFX 下托 · 电源和模组过线窗','z',214,7,outline,
                     round_rect(78,78.5,84,49,9),round_rect(18,83,46,42,7),
                     round_rect(23,128.5,13,3.5,1.5),round_rect(46,128.5,13,3.5,1.5))
        base=pocket(base,'PsuSeat','SFX 下承台',(69.6,70.6,219),(100.8,64.4,3))
        base=fuse('StopsFloor','下托 · 两个限位角',base,profile('FloorLugs','限位角','z',220.8,6.2,
                [(66.7,138),(66.7,121.5),(69.6,121.5),(69.6,135),(83,135),(83,138)],
                [(157,67.5),(173.5,67.5),(173.5,84),(170.4,84),(170.4,70.6),(157,70.6)]))
        return cut('PowerBottom','下托连接孔',base,holes_z('DowelClearance','四点连接孔',213,9,PIN),
              drilled('PsuBaseScrew','中梁六孔','y',64,7,[(x,217.5,1.8) for x in [70,88.6,107.2,125.8,144.4,163]]))
    outline = [(30,58.2),(177.04,58.2),(177.04,69.1),(195,69.1),(195,84.1),
           (181,84.1),(173.5,91.6),(173.5,108.6),(181,116.1),(195,116.1),
           (195,131.1),(173.5,131.1),(173.5,134.8),(146,134.8),(141.7,139.1),
           (66.5,139.1),(56,131.1),(5,131.1),(5,116.1),(56,116.1),
           (66.5,105.6),(66.5,94.6),(56,84.1),(5,84.1),(5,66.6),(30,66.6)]
    base=profile('PowerClamp','SFX 上托 · 电源窗与扎带孔','z',340,6,outline,
                 round_rect(78,78.5,84,49,9),round_rect(28,74,20,4,1.8),round_rect(28,121,20,4,1.8))
    base=pocket(base,'PsuTopSeat','SFX 上承台',(69.6,70.6,339),(100.8,64.4,5.2))
    base=fuse('StopsCap','上托 · 三点限位',base,profile('TopLugs','限位角','z',334,6.2,
            [(66.5,67.5),(82.5,67.5),(82.5,70.6),(69.6,70.6),(69.6,83.5),(66.5,83.5)],
            rect(170.4,116.5,3.1,16),rect(122,135,18,3.3)))
    return cut('PowerCap','上托连接孔',base,holes_z('UpperCapDrill','四点连接孔',339,8,[(10,75.1),(10,124),(190,77),(190,123.1)]),
            drilled('PsuCapScrew','中梁连接','y',67,10,[(41.72,342.96,1.8),(151.72,342.96,1.8)]))
def spring_unit(pos,turn,down=False):
    # One concave cable saddle, in the local YZ plane. The shallow arcs at
    # the entry allow the cable to snap in without sharp corners.
    section=[(0,-6.5),(3.3,-6.5),(4.8,-5.0),(8,-6.06,11.15,-5.15),
             (11.58,-4.08,10.47,-3.08),(8,-3.92,4.5,0),(8,3.92,10.47,3.08),
             (11.58,4.08,11.15,5.15),(8,6.06,4.8,5),(3.3,6.5),(0,6.5)]
    part=profile('ClipSection','理线卡 · 弹片截面','x',-7.5,15,section)
    rot=App.Rotation(V(0,1,0),turn)
    if down:rot=rot.multiply(App.Rotation(V(1,0,0),180))
    part.Placement=App.Placement(V(*pos),rot)
    return part
def bottom_clip():
    # Braced pedestal on the GPU side of the lower spine.
    brace=profile('ClipBrace','下卡座 · 三角支撑','x',149.46,9.48,[(39.86,118.2),(52.4,102.4),(52.4,123),(39.86,123)])
    foot=box('ClipBlock','下卡座 · 支承面',(147.85,43.2,118.2),(12.7,9.1,15))
    return fuse('BottomClip','理线夹与悬臂',brace,foot,spring_unit((154.2,43.5,125.7),90,True))
def duct(screen):
    # Two editable B-splines pass through points on transverse sections of the
    # original deflector. Their internal control geometry is exposed in Sketcher.
    s=plane('Flow','导风板 · 内外样条','z',44)
    outer=[(153,10),(152.65,11.33),(152.13,12.71),(151.17,14.61),(149.19,18),(146.4,22.3),
           (141.29,29.8),(137.48,35),(134,39.26),(128.63,45.57),(125,50)]
    inner=[(120,50),(121.83,48.05),(124.91,44.42),(127.74,40.74),(131.76,35),(135.18,29.65),
           (137.72,25.3),(140.38,20.23),(142.02,16.54),(143.37,12.66),(144,10)]
    curves=[]
    for pts,tail in [(outer,inner[0]),(inner,outer[0])]:
        b=Part.BSplineCurve()
        b.interpolate([point(*p) for p in pts])
        if pts is inner:
            # The hand-fitted inner splines share the interpolation knots
            # but have distinct control points for 14 (screen) and A3.
            poles=[
                (120.62350838116913, 49.36254855556837),
                (122.31801164751698, 47.55374702768875),
                (124.91371671489757, 44.4731267856276),
                (128.24244121529236, 40.1307889666781),
                (131.67310586796393, 35.20568169496707),
                (134.98633214190596, 30.044220524877897),
                (137.86209377652716, 25.11712385825058),
                (140.18333291287476, 20.759812930484053),
                (142.07802630059547, 16.53949852341185),
                (143.30072980292735, 13.116196115156788),
                (143.83329644069926, 10.897742441890413)] if screen else [
                (120.61284657417757, 49.37404330167357),
                (122.3008082092182, 47.57274356322871),
                (124.88893797618239, 44.503599634541295),
                (128.21239874684616, 40.17077374241325),
                (131.6498521688714, 35.23944775062394),
                (134.96491376025628, 30.078075000206464),
                (137.8418352609936, 25.152096946505257),
                (140.16997887728965, 20.785604823014005),
                (142.06588281223682, 16.56705408978653),
                (143.29499069002034, 13.132294860626246),
                (143.8310467831156, 10.904819955688906)]
            for i,(x,y) in enumerate(poles,2):
                b.setPole(i,point(x,y))
        curves.extend([b,Part.LineSegment(point(*pts[-1]),point(*tail))])
    ids=s.addGeometry(curves,False)
    s.addConstraint([Sketcher.Constraint('Coincident',i,2,j,1) for i,j in zip(ids,ids[1:]+ids[:1])])
    for i in (ids[0],ids[2]):s.exposeInternalGeometry(i)
    body=pad(s,'Vane','导风板 · 样条曲面',304)
    body=pocket(body,'VaneEnd','下安装耳退让',(118,18,43),(36,33,15))
    body=pocket(body,'NarrowSection','下半段回风间隙',(118,35,57),(36,16,136))
    body=pocket(body,'AirGuideTip','顶端让位',(118,8,325),(36,10,24))
    if screen:
        body=pocket(body,'GlassPocket','屏幕下沿和背面间隙',(140.45,7,237.25),(14,6.1,88))
        body=pocket(body,'TopGlassPocket','屏幕上沿间隙',(139,7,324.8),(15,11.6,24))
    body=fuse('GuideMount','卡尾固定耳',body,box('Tab','卡尾 · 加厚',(124,39.32,340),(10,10.68,8)))
    return cut('DuctInserts','导风板嵌件孔',body,holes_z('LowerDuct','底部孔',43,11,[(148,13)]),
               holes_z('UpperDuct','顶部孔',340,9,[(130,47)],1.8 if screen else 1.77,False))
def shield():
    body=profile('Guard','理线护板 · 阶梯与斜边','y',100,5,
            [(185.51,44.95),(189.98,44.95),(189.98,54.45),(195.98,54.45),(195.98,197.24),
             (189.98,203.24),(189.98,208.95),(185.51,208.95),(185.51,198.95),(180.98,198.95),
             (180.98,54.45),(185.51,54.45)])
    # The return follows changes of side wall thickness while leaving 0.02 mm nominal.
    sk=body.Base
    for i in [3,4]:
        q=sk.addConstraint(Sketcher.Constraint('DistanceX',i,2,195.98))
        sk.setExpression('Constraints[%d]'%q,'199.98 mm - Fit.Skin')
    body=fuse('GuardTab','护板 · 上耳',body,box('BridgeTab','护板上端座',(185.51,88,198.95),(4.47,7.2,10)))
    return cut('GuardHoles','护板紧固孔',body,drilled('GuardDrill','护板 · 端孔','x',185,6,[(97.51,48.97,1.8),(91.23,206.36,1.8)]))
def screen_plug():
    body=front_profile('PlugBlank','屏幕侧盖 · R0.45','z',239.74,84.8,round_rect(118,2.37,10.35,8.36,.45))
    return front_pocket(body,'PlugNotch','顶端小缺口',(118.9,5.91,323.8),(4,2.58,1))
def io_body(right):
    # Mating half shells for the front harness. Slots at the back include
    # allowance for the connector housings. Lettering is omitted.
    x=168.88 if right else 160.85
    main=front_profile('IOBlank','前置组件 · 分体侧板','x',x,7.97,[(4.02,65.65),(20,65.65),(20,89.4),(22,89.4),
                    (22,94.24),(35,94.24),(35,156.35),(4.02,156.35)])
    y,l=(8.1,3.9) if right else (12.06,5)
    ears=front_profile('Ears','上下装配耳','y',y+l,l,rect(160.85,52.7,16,12.95),rect(160.85,156.35,16,14.45))
    main=fuse('IOStock','端耳与连接壳',main,ears)
    main=cut('IOBolts','两处固定耳及按钮槽',main,front_drilled('IOMount','固定耳孔','y',18,10,[(168.85,59.1,1.84),(168.8,164.4,1.84)]),
           front_drilled('PowerShank','开关套筒 Ø12','y',21,18,[(168.85,80.65,6.03)]))
    main=cut('ButtonStep','开关沉台',main,front_drilled('KeyStep','按钮面板沉台','y',7,4,[(168.85,80.65,8.45)]))
    main=cut('IOJackBody','插座后腔',main,front_profile('CableOut','两处数据线腔','y',36,25.7,rect(162.74,97.15,12.22,23.36),rect(164.44,135.33,8.82,16.89)))
    main=cut('FrontSockets','接口外壳沉台',main,front_profile('SignalSockets','圆角插座沉台','y',10.6,7.6,
           round_rect(162.7,89.85,12.3,37.32,4.3),round_rect(164.52,128.15,8.66,31.65,4.28)))
    r=1.75 if right else 1.8
    main=cut('CableClamp','左右半壳连接孔',main,front_drilled('CableBolts','横向固定孔','x',160,18,[(12,68.85,r),(15.95,94.2,r),(16.16,131.86,r)]))
    if not right:
        main=cut('CableHead','侧向沉孔',main,front_drilled('CableSeats','沉孔','x',160,2.55,[(12,68.85,3),(15.95,94.2,3),(16.16,131.86,3.05)]))
    return main
def lid_stock():
    slab=plan_round('CapOutline','顶盖外形 · 圆角 R6.5',0,4,9.5,9.5,181,131,6.5)
    slab=edge_detail(slab,'CoverChamfer','顶盖 · C1',4,1)
    return cut('MagneticCover','顶盖 · 磁铁座',slab,holes_z('CoverBores','顶盖磁铁 Ø15',-1,2.403,[(35,75),(130.5,75)],7.5,False))
def vent_lid():
    slab=lid_stock()
    slab=pocket(slab,'FilterSeat','网框腔 · 176 × 49',(12,86.5,-1),(176,49,4))
    bank=[]
    for j in range(6):
        y=94+j*6
        bank.append([(y+.215,2.75),(y+1.785,2.75),(y+3.05,4.25),(y-1.05,4.25)])
    blades=profile('SlatCuts','百叶 · 斜面截形','x',8,'184 mm - Fit.LeftX',*bank)
    blades.Base.setExpression('Placement.Base.x','Fit.LeftX + 8 mm')
    slab=cut('AirLid','顶盖 · 六道斜口',slab,blades)
    slab=cut('FilterHoles','防尘网磁铁孔',slab,holes_z('ScreenMagnets','六处浅孔',2.9,.503,[(x,y) for x in [17.45,99.95,180] for y in [89.5,132.6]],1.55,False))
    slab.setExpression('Placement.Base.z','Fit.FrameLevel + 7.8 mm')
    return slab

def housing(i):
    m=panels(i)
    if not RX:return m
    top=i in (3,9)

    if top:m=cut('TwinSocketNotch','双 8-pin · 缺口',m,win('WallOpening','双 8-pin · 侧壁开口'))
    return m
def foundation():
    base=foot()
    if RX:
        relief=box('ShroudToeRelief','散热器底缘 · 下沉 1 mm',('Fit.LeftX - 2 mm','Fit.FrontY - 1 mm',43),('118 mm - Fit.LeftX','52.7 mm - Fit.FrontY',4))
        base=cut('ToePocket','卡头装入余量',base,relief)
        tools=[cyl('Driver','外排螺钉 · 工具通道',('Fit.Outside'+k,'Fit.OutsideY',-1),4.55,43) for k in 'AB']
        base=cut('FootClearance','两处外排螺钉让位',base,*tools)
    done(base,'01_Base','01  底座 · Base',lower,shell,0,changed=RX)
    # Plate and original C14 surround meet at a straight section clear of all bores.
    left=box('PlateBlank','显卡端板 · 毛坯',(10.1,10.1,40),(116,41.8,3.5))
    ac=ac_socket()
    blank=fuse('RearBlank','端板与 C14 座',left,ac)
    mounting=sketch('PlateFixing','底板连接孔',(0,0,39))
    bores(mounting,[(14,14,1.8),(14,42,1.8),(100,14,1.8),(120,42,1.8),(123,13.75,1.8)])
    tools=[pad(mounting,'PlateFixingTool','安装孔 · Ø3.6',6)]
    video=sketch('VideoOut','3 × DP + HDMI',(0,0,39))
    for x in [38,59,80,102]:
        w,h=(19.4,7.6) if RX else (18,6)
        poly(video,[(x-w/2,42-h/2),(x+w/2,42-h/2),(x+w/2,42+h/2),(x-w/2,42+h/2)])
    tools.append(pad(video,'DisplayOpenings','视频接口窗口',6))
    for j,x in enumerate([38,59.25,80.5,102]):
        tools.append(pill('InnerSlot','内排 %d'%(j+1),x,'Fit.InnerY',39,1.8,3.) if RX else
                     cyl('InnerBolt','内排 %d'%(j+1),(x,'Fit.InnerY',39),'Fit.MountRadius',6))
    for k in 'AB':
        x='Fit.Outside'+k
        tools.append(pill('OuterSlot','外排 '+k,x,'Fit.OutsideY',39,1.8,2.8,'y') if RX else
                     cyl('OuterBolt','外排 '+k,(x,'Fit.OutsideY',39),'Fit.MountRadius',6))
    p=cut('VideoPlate','视频接口与显卡安装孔',blank,*tools)
    global interface
    interface=p
    done(p,'02_GPU_IO','02  显卡端板与电源座 · I/O',lower,plate,10,changed=RX)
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
          [(x,z,1.8) for x,z in ITX_HOLES]+[(133.38,186.05,1.75),(133.33,78.95,1.75)])
    m=pad(s,'SpineBase','下中梁 · 6 mm',6)
    m=fuse('LowerWithClip','下中梁与线卡',m,bottom_clip())
    if RX:m=cut('LowerReturn','双线回折 · 下让位',m,win('SpineLowerWindow','下中梁让位',True))
    done(m,'04_Lower_spine','04  下中梁 · ITX / PCIe',core,rim,1,changed=RX)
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
    clips=[spring_unit((183.1,57.7,z),90) for z in (296,266,236.6)]
    m=fuse('WithShelf','上中梁 · 理线台与交流线三卡扣',m,ledge,rib,*clips)
    # Open the entire 86 × 56 GPU window into the adapter notch. Leave the cap rail intact.
    aperture=profile('ThroughWindow','第三扇贯穿窗 · 右侧敞开','y',74,24,round_rect(-10,271,111,63,8))
    opening=fuse('AirAndPower','贯穿窗与双弯头让位',win('SpineUpperWindow','上中梁及线台让位',True),aperture)
    m=cut('UpperReturn','双线回折 · 上让位',m,opening)
    done(m,'05_Upper_spine','05  上中梁 · 第三扇贯穿窗 / 交流线',core,rim,15,changed=RX)
    done(supply(False),'06_PSU_floor','06  SFX 下托 · 模组线下穿',core,orange,12)
    done(supply(True),'07_PSU_cap','07  SFX 上压板 · 三点限位',core,orange,14)
def case_parts():
    done(housing(19),'08_Lower_V6','08  下壳 · I/O V6',body,shell,19,changed=RX)
    done(housing(3),'09_Upper_screen','09  上壳 · TURZX · 外向进风',body,shell,3,changed=RX)
    done(io_body(True),'10_IO_A','10  前置 I/O · A',body,dark,6)
    done(io_body(False),'11_IO_B','11  前置 I/O · B',body,dark,7)
    done(shield(),'12_Shield','12  线缆护板',body,plate,8)
    done(screen_plug(),'13_Plug','13  屏幕槽塞 · TURZX',body,rim,18)
    done(housing(20),'A1_Lower_V2','A1  下壳 · I/O v2',options,shell,20,False,RX)
    done(housing(9),'A2_Upper_plain','A2  上壳 · 无屏 · 外向进风',options,shell,9,False,RX)

def guide(screen):
    o=duct(screen)
    if RX:
        # Extend the original insert land to meet the crown at its new Z.
        s=sketch('DuctStandSketch','导风板 · 加长耳',(0,0,347.6))
        poly(s,[(126.5,43.7),(133.4,43.7),(133.4,49.95),(126.5,49.95)])
        bores(s,[(130,47,1.8 if screen else 1.77)])
        ext=pad(s,'DuctStand','加长耳 · 热熔螺母孔','Fit.Lift + 0.4 mm')
        o=fuse('LongGuide','卡尾导流延长',o,ext)
    return o
# Eight shell inserts, two guide anchors. The screen build omits the starred
# fastener at (148,13). The optional clear hole remains in both top frames.
BOLTS=[(10,59),(10,110),(22,140),(160,140),(190,105),(190,35),(160,10),(124.49,11.75)]
GUIDE=[(148,13),(130,47)]
def collar():
    # Same fixed interfaces as the original FF04. Only the outside wall moves.
    xy=[(0,52),(0,135),(4.393398282,145.606601718,15,150),(185,150),
        (195.606601718,145.606601718,200,135),(200,15),(195.606601718,4.393398282,185,0),
        (121,0),(118.878679656,.878679656,118,3),(118,15),
        (118.585786438,16.414213562,120,17),(185,17),(185,135),(15,135),(15,52)]
    ring=driven_profile('LengthRing','加高框 · 原孔位',348,'Fit.Lift',xy,{0,2},{6,8},
                        {2:(1,-1),4:(-1,-1),6:(-1,1)},[(x,y,1.95) for x,y in BOLTS+GUIDE[:1]])
    # Relieve the inside of the wider lands without moving any of the eight bolt axes.
    return cut('CrownRiser','加高框 · 减重孔',ring,
              box('LiftFrontA','前沿减重 A',(132,'Fit.FrontY + 5 mm',347),(22,'3 mm - Fit.FrontY','Fit.Lift + 2 mm')),
              box('LiftFrontB','前沿减重 B',(166,'Fit.FrontY + 5 mm',347),(15,'3 mm - Fit.FrontY','Fit.Lift + 2 mm')),
              box('LiftSide','左沿减重',('Fit.LeftX + 5 mm',65,347),('2 mm - Fit.LeftX',38,'Fit.Lift + 2 mm')))


def top_plate():
    slab=plan_round('TopStock','顶框毛坯 · R15',0,12,0,0,200,150,15)
    slab=edge_detail(slab,'CrownRound','顶框上沿 · R4.5',12,4.5,'Fillet')
    slab=edge_detail(slab,'CrownBevel','顶框下沿 · C1',0,1)
    shell0=cut('TopPan','顶盖内腔 · 底厚 4',slab,
         plan_round('InsetTop','顶盖腔 · R9',4,10,7,7,186,136,9))
    d.recompute()
    jj=[j for j,e in enumerate(shell0.Shape.Edges,1) if abs(e.BoundBox.ZMin-12)<.001 and
        abs(e.BoundBox.ZMax-12)<.001 and e.BoundBox.XMin>6.9+cfg.LeftX.Value and e.BoundBox.YMin>6.9+cfg.FrontY.Value
        and e.BoundBox.XMax<193.1 and e.BoundBox.YMax<143.1]
    assert len(jj)==8,jj
    inner=add('Part::Chamfer','TopRebate','顶框内缘 · C1')
    inner.Base=shell0;inner.Edges=[(i,1.,1.) for i in jj];hide(shell0)
    bosses=[]
    for x in (35,130.5):
        shoulder=add('Part::Cone','BossShoulder','磁铁座 · 锥面')
        shoulder.Radius1=14.5;shoulder.Radius2=12.5;shoulder.Height=2;at(shoulder,x,75,4)
        bosses.append(fuse('MagnetBoss','磁铁座 · Ø25',shoulder,cyl('BossFace','磁铁座面',(x,75,6),12.5,1.8)))
    plate0=fuse('Deck','顶框及磁铁台',inner,*bosses)
    tools=[profile('PSUWindow','电源散热口 · 141 × 40 R10','z',-1,6,round_rect(29.5,90,141,40,10)),
           profile('CableWindow','走线窗 · 35 × 40 R10','z',-1,6,round_rect(135.5,20,35,40,10))]

    for x in (35,130.5):
        tools.append(cyl('MagnetSeat','磁铁沉孔 · Ø15',(x,75,6.397),7.5,4))
    s=sketch('CrownFastening','八处壳体与两处导风板通孔',(0,0,-1))
    bores(s,[(x,y,1.8) for x,y in BOLTS+GUIDE])
    tools.append(pad(s,'CrownDrill','顶框连接孔',6))
    for x in [48,76.5,105]:
        tools.append(pill('TailSlot','可选卡尾长孔',x,'Fit.TopRowY',-1,1.8,9.) if RX else
                     cyl('TailMount','5070 Ti 卡尾孔',(x,'Fit.TopRowY',-1),'Fit.MountRadius',6))
    p=cut('TopFrame','顶框与卡尾定位',plate0,*tools)
    p.setExpression('Placement.Base.z','Fit.FrameLevel')
    return p

def lids():
    if RX:done(collar(),'15_Lift','15  卡长补偿框 · Lift',crown,orange,None,True,True)
    done(top_plate(),'16_Top_frame','16  顶框 · 顶端固定',crown,rim,16,changed=RX)
    lid=vent_lid()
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
    closed=lid_stock()
    ribs=sketch('LidGrooves','六道顶盖装饰槽',(8,0,0),App.Rotation(V(1,1,1),120))
    ribs.setExpression('Placement.Base.x','Fit.LeftX + 8 mm')
    for j in range(6):
        y=125-6*j
        poly(ribs,[(y-1,3),(y+1,3),(y+2.6782,5),(y-2.6782,5)])
    closed=cut('ScoredLid','封闭顶盖 · 六槽',closed,pad(ribs,'SixGrooves','装饰槽','184 mm - Fit.LeftX'))
    closed.setExpression('Placement.Base.z','Fit.FrameLevel + 7.8 mm')
    done(closed,'A4_Lid_solid','A4  无通风口顶盖',options,shell,13,False)
def test_piece():
    # Short open-backed gauge. The bottom face locates on the GPU I/O end.
    # A long narrow tongue reproduces the distance to the same two window edges.
    a=box('Straightedge','定位尺 · 尺身',(0,0,0),(2.4,7,'Fit.EndZ - Fit.PortPlane + 6 mm'))
    b=box('GaugeToe','I/O 端挡边',(0,0,-2),(12,25,2))
    c=box('GaugeLow','近端窗口边',(0,0,'Fit.StartZ - Fit.PortPlane - 6 mm'),(2.4,29,6))
    e=box('GaugeHigh','远端窗口边',(0,0,'Fit.EndZ - Fit.PortPlane'),(2.4,29,6))
    h=fuse('GaugeStock','供电口试尺',a,b,c,e)
    small=[]
    for field in ('FirstSocket','SecondSocket'):
        small.append(box('CentreTick','插座中心标记',(-1,4,'Fit.'+field+' - 0.4 mm'),(5,5,.8)))
    return cut('TestGauge','开口定位试尺',h,*small)
def envelope():
    refs=[]
    def ref(obj,c,trans=45):
        refgroup.addObject(obj);color(obj,c);obj.ViewObject.Transparency=trans
        refs.append(obj);return obj
    for j,key in enumerate(['FirstSocket','SecondSocket'] if RX else ['FirstSocket']):
        z='Fit.PortPlane + Fit.'+key+' - Fit.PlugWidth / 2'
        if RX:
            # Separate mating body from external return leg. These are clearance
            # limits, not a specification for a commercial cable.
            p=box('MatingPlug','8-pin %d · 插头'%(j+1),('Fit.EdgeX - 18 mm','Fit.SocketY - 8 mm',z),
                  (18,16,'Fit.PlugWidth'))
            t=box('Turn','180° 回折',('Fit.EdgeX - 18 mm','Fit.SocketY + 8 mm',z),
                  (15,'68 mm - Fit.SocketY - 8 mm','Fit.PlugWidth'))
            u=box('Lead','背板后方走线',('Fit.EdgeX - 3 mm',52,z),('58 mm - Fit.EdgeX',16,'Fit.PlugWidth'))
            ref(fuse('TwinPlug','8-pin %d · 低矮接头校核体'%(j+1),p,t,u),orange,18)
        else:
            ref(box('OriginalPlug','16-pin · 位置参考',(-5.5,37,z),(5.5,30,'Fit.PlugWidth')),orange)
    blank=sketch('InfillOutline','原 3MF 网片边界 · 49 × 176 mm')
    poly(blank,[(12,86.5),(188,86.5),(188,135.5),(12,135.5)])
    bores(blank,[(x,y,1.55) for x in (17.45,100,180.05) for y in (89.5,132.6)])
    net=pad(blank,'InfillSheet','网片包络 · 打印用原 3MF',.6)
    net.setExpression('Placement.Base.z','Fit.FrameLevel + 10.2 mm')
    ref(net,plate,65)
    return refs
def make(name):
    global d,lower,core,crown,body,refgroup,options
    finished.clear()
    d=App.newDocument(name)
    settings()
    lower=group('Foot','01  |  底座与端板')
    core=group('Spine','02  |  中梁与电源')
    body=group('Shell','03  |  壳体与导风板')
    crown=group('Crown','04  |  顶框与上盖')
    options=group('Variants','05  |  替换件 · 单独切换')
    refgroup=group('Reference','06  |  双 8-pin 弯头与顶盖网片 · 核对用')
    foundation();spines();case_parts()
    done(guide(True),'14_Guide_screen','14  导风板 · TURZX',body,orange,4,True,True)
    done(guide(False),'A3_Guide_plain','A3  导风板 · 无屏',options,orange,21,False,RX)
    lids()
    if RX:
        gauge=group('Gauges','07  |  校对尺 · 单独打印')
        done(test_piece(),'T1_Power_gauge','T1  双 8-pin 孔位试尺',gauge,orange,None,False,True)
        for o,key,name,start,end in [(interface,'T2_IO_gauge','T2  接口端试片',(20,9,40),(113.5,52,41.6)),
                                     (next(o for o,k,_,_ in finished if k=='16_Top_frame'),'T3_Tail_gauge','T3  显卡尾端试片',(29,30,0),(119,50,1.6))]:
            h=box('TestSlice','试片范围',start,tuple(b-a for a,b in zip(start,end)))
            if key.startswith('T3'): h.setExpression('Placement.Base.z','Fit.FrameLevel')
            # A non-owning link avoids sharing the tree node of the printable part.
            ln=add('App::Link','PlateLink','引用 · '+name)
            ln.LinkedObject=o
            ln.LinkTransform=True
            z=add('Part::Common','FitSlice',name)
            z.Base=ln;z.Tool=h;z.Refine=True
            hide(h,ln)
            done(z,key,name,gauge,orange,None,False,True)
    envelope()
    d.recompute()
    errors=[o.Name for o in d.Objects if 'Invalid' in o.State]
    assert not errors,errors
    # Store only the final features as visible, not tools, alternatives, or reference checks.
    shown=[o.Name for o,key,visible,_ in finished if visible]
    for o in d.Objects:
        if o.isDerivedFrom('Part::Feature') or o.TypeId=='Sketcher::SketchObject':
            o.Visibility=o.Name in shown
    options.Visibility=True
    for o in options.Group:o.Visibility=False
    if RX:gauge.Visibility=False
    refgroup.Visibility=False
    d.recompute()
    v=Gui.getDocument(d.Name).activeView()
    v.setCameraOrientation(App.Rotation(V(),V(0,0,1),V(-.54,1,.37),'ZYX'))
    v.fitAll()
    return d
