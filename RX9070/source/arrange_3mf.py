"""Build the P1S multi-plate project from the checked RX 9070 print ZIP."""

import argparse
import json
import subprocess
from io import BytesIO
from math import ceil, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import NAMESPACE_URL, uuid5
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import shapely as sh
import trimesh as tm
from ff04_paths import PRINT, PROJECT
from measurements import COMMON

# (part prefix, rotation around Z in degrees, centre X, centre Y).
# Undo the original in-plane rolls to match the user's reference layout.
# Parts 14 and A3 need a diagonal for their full 313 mm span.
PLATES = [
    ("01 底座", [("01", 90, 128, 128)]),
    ("A2 无屏上壳", [("A2", 111.611344, 128, 128)]),
    ("A1 无屏下壳", [("A1", 112.233374, 128, 128)]),
    ("16 顶框", [("16", 35, 128, 128)]),
    ("04 下中梁 + 02 显卡端板", [("04", 4, 132, 100.5), ("02", 0, 132, 224.5)]),
    ("05 上中梁 + 10、11 接口夹座", [("05", 79.862567, 128, 128), ("10", 90, 32, 128), ("11", 90, 224, 128)]),
    ("06、07 电源托架 + 12 护线板", [("06", 90, 76, 115), ("07", 90, 181, 115), ("12", 0, 128, 232)]),
    ("A4 封闭顶盖", [("A4", 0, 128, 128)]),
    ("A3 无屏导风板", [("A3", 2.5, 128, 128)]),
    ("15 加高框 + 03 主板托架", [("15", 0, 132, 85), ("03", 0, 132, 210)]),
    ("08 带屏下壳", [("08", 118.618215, 128, 128)]),
    ("09 带屏上壳", [("09", 117.73365, 128, 128)]),
    ("14 带屏导风板 + 13 槽塞", [("14", -2.5, 128, 128), ("13", 32.451048, 78, 56)]),
    ("17、18 通风顶盖与网框", [("17", 0, 94, 128), ("18", 0, 201, 128)]),
    ("T1、T2、T3 试装量规", [("T1", 0, 128, 159), ("T2", 0, 73, 105), ("T3", 0, 182, 105)]),
]
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
PROD = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
REL = "http://schemas.openxmlformats.org/package/2006/relationships"
MODEL_REL = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"
BASIS = "1 0 0 0 1 0 0 0 1"
IDENTITY = BASIS + " 0 0 0"


def uid(key):
    return str(uuid5(NAMESPACE_URL, "ff04/rx9070/" + str(key)))


def xml(node):
    return ET.tostring(node, encoding="utf-8", xml_declaration=True)


def model():
    root = ET.Element(
        "model",
        unit="millimeter",
        xmlns=CORE,
        requiredextensions="p",
        **{"xmlns:p": PROD, "xmlns:BambuStudio": "http://schemas.bambulab.com/package/2021"},
    )
    ET.SubElement(root, "metadata", name="BambuStudio:3mfVersion").text = "1"
    return root


def metadata(parent, **entries):
    for k, v in entries.items():
        ET.SubElement(parent, "metadata", key=k, value=str(v))


def relationships(files):
    rels = ET.Element("Relationships", xmlns=REL)
    for i, path in enumerate(files, 1):
        ET.SubElement(rels, "Relationship", Target="/" + path, Type=MODEL_REL, Id=f"rel-{i}")
    return xml(rels)


def object_xml(number, vertices, faces):
    root = model()
    res = ET.SubElement(root, "resources")
    obj = ET.SubElement(res, "object", id=number, type="model", **{"p:UUID": uid("mesh" + number)})
    mesh = ET.SubElement(obj, "mesh")
    vs = ET.SubElement(mesh, "vertices")
    for x, y, z in vertices:
        ET.SubElement(vs, "vertex", x=f"{x:.12g}", y=f"{y:.12g}", z=f"{z:.12g}")
    fs = ET.SubElement(mesh, "triangles")
    for a, b, c in faces:
        ET.SubElement(fs, "triangle", v1=str(a), v2=str(b), v3=str(c))
    ET.SubElement(root, "build")
    return xml(root)


def arrange(z, kit, settings, application):
    assert settings["printer_model"] == "Bambu Lab P1S" and settings["nozzle_diameter"] == ["0.4"]
    assert len(settings["filament_settings_id"]) == 1, "Use a single-filament template"
    assert settings["printable_area"] == ["0x0", "256x0", "256x256", "0x256"]
    assert settings["bed_exclude_area"] == ["0x0", "18x0", "18x28", "0x28"]
    bed = sh.box(0, 0, 256, 256).difference(sh.box(0, 0, 18, 28))
    root = model()
    ET.SubElement(root, "metadata", name="Application").text = application
    ET.SubElement(root, "metadata", name="Title").text = "FF04 PRIME RX 9070 · P1S"
    resources = ET.SubElement(root, "resources")
    build = ET.SubElement(root, "build", **{"p:UUID": uid("build")})
    config = ET.Element("config")
    plates = []
    files = []
    paths = [p for p in kit.namelist() if p.endswith(".stl")]
    stls = {Path(p).stem[:2]: p for p in paths}
    assert len(paths) == len(stls) == 25
    # Bambu Studio positions plates in rows, separated by 20% of the bed.
    columns = ceil(sqrt(len(PLATES)))
    for j, (title, parts) in enumerate(PLATES):
        plate = ET.Element("plate")
        metadata(
            plate,
            plater_id=j + 1,
            plater_name=title,
            locked="false",
            filament_map_mode="Auto For Flush",
            filament_maps=1,
            filament_volume_maps=0,
        )
        plates.append(plate)
        occupied = []
        origin = np.array([j % columns, -(j // columns), 0]) * 256 * 1.2
        for key, angle, x, y in parts:
            path = stls.pop(key)
            name = Path(path).stem
            m = tm.load_mesh(BytesIO(kit.read(path)), file_type="stl")
            assert m.is_volume and m.body_count == 1 and m.extents[2] < float(settings["printable_height"]), name
            m.apply_transform(tm.transformations.rotation_matrix(np.deg2rad(angle), [0, 0, 1]))
            m.apply_translation(-m.bounds.mean(axis=0))
            centre = np.array([x, y, -m.bounds[0, 2]])
            # Reserve room for brims and keep the front-left exclusion zone clear.
            hull = sh.convex_hull(sh.multipoints(m.vertices[:, :2] + centre[:2]))
            assert bed.contains(hull) and bed.boundary.distance(hull) >= 9, (key, hull.bounds)
            assert all(hull.distance(old) >= 12 for old in occupied), key
            print(
                j + 1,
                key,
                "edge",
                round(bed.boundary.distance(hull), 2),
                "gap",
                min((round(hull.distance(old), 2) for old in occupied), default="-"),
            )
            occupied.append(hull)
            mid = str(2 * len(files) + 1)
            oid = str(2 * len(files) + 2)
            target = f"3D/Objects/object_{mid}.model"
            files.append(target)
            z.writestr(target, object_xml(mid, m.vertices, m.faces))
            obj = ET.SubElement(resources, "object", id=oid, type="model", **{"p:UUID": uid("obj" + oid)})
            ET.SubElement(
                ET.SubElement(obj, "components"),
                "component",
                objectid=mid,
                transform=IDENTITY,
                **{"p:path": "/" + target, "p:UUID": uid("component" + mid)},
            )
            tf = BASIS + " " + " ".join(f"{n:.12g}" for n in centre + origin)
            ET.SubElement(build, "item", objectid=oid, transform=tf, printable="1", **{"p:UUID": uid("item" + oid)})
            entry = ET.SubElement(config, "object", id=oid)
            metadata(entry, name=name, extruder=1)
            ET.SubElement(entry, "metadata", face_count=str(len(m.faces)))
            p = ET.SubElement(entry, "part", id=mid, subtype="normal_part", uuid=uid("part" + mid))
            metadata(p, name=name, matrix="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1")
            ET.SubElement(
                p,
                "mesh_stat",
                face_count=str(len(m.faces)),
                edges_fixed="0",
                degenerate_facets="0",
                facets_removed="0",
                facets_reversed="0",
                backwards_edges="0",
            )
            metadata(
                ET.SubElement(plate, "model_instance"), object_id=oid, instance_id=0, identify_id=100 + int(oid)
            )
    assert not stls
    config.extend(plates)
    types = ET.Element("Types", xmlns="http://schemas.openxmlformats.org/package/2006/content-types")
    ET.SubElement(
        types, "Default", Extension="rels", ContentType="application/vnd.openxmlformats-package.relationships+xml"
    )
    ET.SubElement(
        types, "Default", Extension="model", ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"
    )
    z.writestr("[Content_Types].xml", xml(types))
    z.writestr("_rels/.rels", relationships(["3D/3dmodel.model"]))
    z.writestr("3D/3dmodel.model", xml(root))
    z.writestr("3D/_rels/3dmodel.model.rels", relationships(files))
    z.writestr("Metadata/model_settings.config", xml(config))
    z.writestr("Metadata/project_settings.config", json.dumps(settings, ensure_ascii=False, indent=2))


def verify(path):
    with ZipFile(path) as z:
        assert z.testzip() is None and not any(n.endswith(".gcode") for n in z.namelist())
        config = ET.fromstring(z.read("Metadata/model_settings.config"))

        def field(node, key):
            return node.find(f"metadata[@key='{key}']").get("value")

        objects = {o.get("id"): field(o, "name") for o in config.findall("object")}
        assert len(objects) == 25
        for i, (p, (title, parts)) in enumerate(zip(config.findall("plate"), PLATES, strict=True), 1):
            assert field(p, "plater_name") == title and int(field(p, "plater_id")) == i
            actual = [objects[field(m, "object_id")][:2] for m in p.findall("model_instance")]
            assert sorted(actual) == sorted(k for k, *_ in parts), title
            assert z.getinfo(f"Metadata/plate_{i}.png").file_size > 0


def main():
    filename = COMMON + "_P1S.3mf"
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--template",
        type=Path,
        default=PROJECT / "print" / filename,
        help="Trusted project to supply printer, process and filament settings",
    )
    ap.add_argument("--studio", type=Path, default=Path("/Applications/BambuStudio.app/Contents/MacOS/BambuStudio"))
    args = ap.parse_args()
    # Reuse only the project settings. Seam painting, variable layers and brim
    # anchors in a different model belong to that geometry and cannot be reused.
    with ZipFile(args.template) as ref:
        settings = json.loads(ref.read("Metadata/project_settings.config"))
        app = ET.fromstring(ref.read("3D/3dmodel.model")).find("{*}metadata[@name='Application']").text
    target = PRINT / filename
    with TemporaryDirectory(dir=PRINT) as tmp:
        work = Path(tmp).resolve()
        raw = work / filename
        output = work / "export"
        output.mkdir()
        (work / "profile").mkdir()
        with ZipFile(PRINT / (COMMON + "_Print.zip")) as kit, ZipFile(raw, "w", ZIP_DEFLATED) as z:
            arrange(z, kit, settings, app)
        # Let Studio create fresh previews, object IDs and native metadata.
        subprocess.run(
            [
                str(args.studio.resolve()),
                "--datadir",
                str(work / "profile"),
                "--debug",
                "1",
                "--allow-newer-file",
                "--arrange",
                "0",
                "--orient",
                "0",
                "--outputdir",
                str(output),
                "--export-3mf",
                filename,
                str(raw),
            ],
            cwd=work,
            check=True,
        )
        verify(output / filename)
        (output / filename).replace(target)
    print(target)


if __name__ == "__main__":
    main()
