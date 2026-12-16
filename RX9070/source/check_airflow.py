"""Geometric clearance and normal projected open areas for the SFX case."""
import FreeCAD as App
import Part

V = App.Vector


def box(x,y,z,w,h,l):
    return Part.makeBox(w,h,l,V(x,y,z))


def inspect_airflow(d,bounds):
    assert bounds(d.SFX.Shape)==[70,71,219,170,134.5,344]
    assert bounds(d.PlugSpace.Shape)==[48,76.5,229,192,123.5,330]
    for o,axis,position in [(d.PowerGuard,1,134.5),(d.ModularSockets,0,70),(d.ACBezel,0,170)]:
        s=o.Shape.copy()
        s.Placement=o.getGlobalPlacement()
        assert position in (bounds(s)[axis],bounds(s)[axis+3]),o.Name

    # Check the actual holes on the tray tabs, including the annulus around
    # each hole. Keep the two attachment points on the upper rail intact.
    def mount(p,base,axis,h):
        def volume(r):
            return p.Shape.common(Part.makeCylinder(r,h,V(*base),axis)).Volume
        assert volume(1.79)<1e-5,(p.Name,base)
        assert abs(volume(2.7)-3.141592653589793*(2.7**2-1.8**2)*h)<1e-4,(p.Name,base)
    for x,y in [(7,87.5),(193,79.5),(37,143),(128.8,143)]:
        mount(d.PowerBottom,(x,y,214),V(0,0,1),7)
    for x,y in [(10,75.1),(10,124),(190,77),(190,123.1)]:
        mount(d.PowerCap,(x,y,340),V(0,0,1),6)
    for x in (41.72,151.72):
        mount(d.UpperReturn,(x,52,342.96),V(0,1,0),6)
        mount(d.PowerCap,(x,58.2,342.96),V(0,1,0),8.8)

    # Verify the built cutter solids, including both styles of upper shell.
    # Every column must end on the same pair of horizontal lines. Use the
    # lower-shell tools as the reference for column centres and stagger.
    def columns(*tools):
        spans={}
        for tool in tools:
            for slot in tool.Shape.Solids:
                bb=slot.BoundBox
                spans.setdefault(round(bb.Center.x,3),[]).append((round(bb.ZMin,3),round(bb.ZMax,3)))
        return {x: sorted(z) for x,z in spans.items()}
    for suffix in ('','001'):
        lower=columns(d.getObject('BackVents'+suffix).Tool)
        upper=columns(d.getObject('SFXIntake'+suffix),d.getObject('GPUExhaust'+suffix))
        assert len(lower)==12 and set(upper)==set(lower)|{14.1,25.1}
        assert {(z[0][0],z[-1][1]) for z in upper.values()}=={(235.5,331.5)}
        assert all(len(upper[x])==len(lower[x])-1 for x in lower)
        assert len({tuple(z) for z in upper.values()})==2
    grille=dict(aligned_columns=len(lower),columns_x_mm=sorted(upper),z_limits_mm=[235.5,331.5])

    # Project along +Y. A one-mm slice through the constant wall section
    # gives areas in mm². The disk is the fan's swept circle, not a flow rate.
    def window(y,depth):
        b=box(11,y,275.5,86,depth,56)
        return b.makeFillet(9,[e for e in b.Edges if abs(e.tangentAt(0).y)>.999])
    path=window(51,84)
    assert window(49.5,1.5).common(d.GPUBackPlate.Shape).Volume<1e-5
    assert path.common(d.UpperReturn.Shape).Volume<1e-5
    # Do not count the shallow plenum behind the overlapping part of the SFX
    # body as a straight path. Project all occupied plug bodies onto XZ.
    w=window(147.25,1)
    free=w.cut(box(70,147,270,110,2,70))
    plugs=free
    for s in d.ModularSpace.Shape.Solids:
        b=s.BoundBox
        plugs=plugs.cut(box(b.XMin,147,b.ZMin,b.XLength,2,b.ZLength))
    intake=Part.makeCylinder(46,1,V(120,147.25,281.5),V(0,1,0))
    side=box(197,79.5,229,1,46,69)
    results={}
    for wall in (d.TwinSocketNotch,d.TwinSocketNotch001):
        def exposed(mask):
            return round(mask.Volume-mask.common(wall.Shape).Volume,2)
        row=dict(gpu_window=round(w.Volume,2),gpu_past_psu=round(free.Volume,2),
                 gpu_through_grille=exposed(free),gpu_with_all_plugs=exposed(plugs),
                 psu_fan_disk=round(intake.Volume,2),psu_intake=exposed(intake),
                 psu_side_exhaust=exposed(side))
        print(wall.PartID,row,flush=True)
        assert row['psu_intake']>0.4*row['psu_fan_disk'] and row['psu_side_exhaust']>0
        assert row['gpu_through_grille']>row['gpu_with_all_plugs']>0.2*row['gpu_window']
        results[wall.PartID]=row
    assert results[d.TwinSocketNotch.PartID]==results[d.TwinSocketNotch001.PartID]
    return dict(plug_projection_mm=22,rear_grille=grille,
                projected_open_area_mm2=results,thermal_tested=False)
