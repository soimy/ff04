"""Use the original FF04 Adaptive print transforms, for the two-socket RX 9070."""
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
refs=['REF_'+name for name in ('TwinPlug','TwinPlug001','InfillSheet','PowerUnit','Shroud','Fingers')]
for key in refs:
    raw[key]=prints[key]=utils.as_solid(utils.tm.load_mesh(work/(key+'.stl')))
assert len(files)==25 and len(main)==18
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
    z.writestr('README.txt',"""FF04 PRIME RX 9070 · 双 8-pin · SFX 外向进风 · mm
从主板侧看，电源靠左，风扇朝外，模组口在右，交流输入在左。05、06、07 和上壳 09（无屏选 A2）应成套使用。
交流延长线沿左侧三个卡扣走，模组线从下托开口引出，避开显卡贯穿窗。两端插头暂按伸出 22 mm 估算，请核对实物。
先打印 00_Test 的 T1、T2、T3。双弯头窗口长 42.5，三边各留 2。请用同包的上下壳与 T1，旧版 T1 的窗口过大。
拆原厂挡板后，用直尺从外排两柱引出安装面，对齐 T1 短挡边内面。用离挡边较远的两个刻口（185.7、205.7），最近的留空。单只转接头沿卡长宽度暂按 18.5，请实测。
暂不支持 RX 9070 XT。靠挡板的第三只弯头及线束可能干涉下中梁和 Mini-ITX 主板。打印前请在机壳 FCStd 中按空格显示 06、08 至 12 组，按实际主板复核 CPU 位置和散热器高度。
带屏通风版使用 01_Main 中的 01 至 18 各一件，并另备 19 网片。公开包不含原作网片。无屏版用 A1、A2、A3 替换 08、09、14 并省去 13。封闭顶盖用 A4 替换 17、18、19。
打印前检查平台尺寸、支撑和螺纹。电源方向与原作不同，装机顺序见仓库 README。
19 网片请从原作下载 Case Top Cover Mesh Ver 2 3mf.3mf，按原作说明切片。
FF04MOD BLOCK I · Audibly Tacit，基于 Qiyun 的 FF04 复刻
https://makerworld.com/en/models/2377491-ff04mod-block-i
""".encode('utf-8-sig'))
with zipfile.ZipFile(PRINT/(COMMON+'_Print.zip')) as z:
    assert z.testzip() is None
    assert len(files)==25 and set(z.namelist())=={'README.txt', *(row['file'] for row in files)}
