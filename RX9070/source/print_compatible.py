"""Use the original FF04 Adaptive print transforms, with shared 2/3 socket geometry."""
from pathlib import Path
import sys, json, zipfile
from measurements import COMMON

from ff04_paths import PRINT, CHECKS
import print_mesh as utils

work=Path(sys.argv[1]).resolve()
staging=work/'release'/'Print_PRIME'
rows=json.loads((work/'parts.json').read_text())
main=[]
files=[]
raw={}
prints={}
results={}
for item in rows:
    key=item['id']
    m=utils.tm.load_mesh(work/(key+'.stl'))
    raw[key]=utils.as_solid(m)
    if item['active']:main.append(key)
    sub='01_Main' if item['active'] else ('00_Test' if key.startswith('T') else '02_Options')
    q,info=utils.printable(m,key,item['source'],sub,staging)
    prints[key]=utils.as_solid(q)
    files.append(dict(id=key,**info))
for path in sorted(work.glob('REF_*.stl')):
    raw[path.stem]=prints[path.stem]=utils.as_solid(utils.tm.load_mesh(path))
refs=[k for k in raw if k.startswith('REF_')]
assert len(files)==25 and len(main)==18 and len(refs)==7
plain=[k for k in main if k[:2] not in ['08','09','13','14']]+[k for k in raw if k[:2] in ['A1','A2','A3']]
for panel,keys in [('screen',main),('plain',plain)]:
    for lid in ['vent','solid']:
        test=keys+refs
        if lid=='solid':
            test=[k for k in test if k[:2] not in ['17','18'] and k!='REF_InfillSheet']+['A4_Lid_solid']
        for label,group in [('posed',raw),('roundtrip',prints)]:
            overlaps=utils.check(group,test)
            print(panel,lid,label,overlaps,flush=True)
            results[panel+'_'+lid+'_'+label]=overlaps
            assert all(v[2]<(.0001 if label=='posed' else .1) for v in overlaps)
CHECKS.mkdir(parents=True,exist_ok=True)
PRINT.mkdir(parents=True,exist_ok=True)
(CHECKS/'print_checks.json').write_text(json.dumps(dict(units='mm',parts=files,intersections_mm3=results),indent=2)+'\n')
with zipfile.ZipFile(PRINT/(COMMON+'_Print.zip'),'w',zipfile.ZIP_DEFLATED) as z:
    for row in files:
        z.write(staging/row['file'],row['file'])
    z.writestr('README.txt',"""FF04 PRIME RX 9070 / RX 9070 XT   ·   共用试装版   ·   mm
先打印 00_Test 的 T1、T2、T3。拆原厂挡板。T1 短挡边贴视频端安装面，三个标记从近到远为 165.7、185.7、205.7。双口卡对后两处，XT 对三处。
RX 9070 双口与安装基准已按实测校正。XT 最近插座距接口端 165.7 由官方图推算，XT 孔位按普通版借用，请先核实。转接头沿卡长宽度按 18.5，尚未实测。XT 靠近接口端的线须绕过下中梁主板固定孔。若弯头过长或线束太厚，请勿强压。
带屏通风版使用 01_Main 中的 01 至 18 各一件，并另备 19 网片。公开包不含原作网片。无屏版用 A1、A2、A3 替换 08、09、14 并省去 13。封闭顶盖用 A4 替换 17、18、19。
与旧版的底座、端板、中梁、上下壳、顶框和试片不要混用。打印前检查平台尺寸、支撑和螺纹。实际安装顺序见 FF04 原指南。
19 网片请从原作下载 Case Top Cover Mesh Ver 2 3mf.3mf，按原作说明切片。
FF04MOD BLOCK I · Audibly Tacit，基于 Qiyun 的 FF04 复刻
https://makerworld.com/en/models/2377491-ff04mod-block-i
""".encode('utf-8-sig'))
with zipfile.ZipFile(PRINT/(COMMON+'_Print.zip')) as z:
    assert z.testzip() is None
    assert len(files)==25 and set(z.namelist())=={'README.txt', *(row['file'] for row in files)}
