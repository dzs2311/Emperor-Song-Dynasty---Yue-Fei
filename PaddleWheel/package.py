from pathlib import Path
import os,sys
import hashlib,xml.etree.ElementTree as ET,sqlite3
out=Path('output')
fx=ET.parse(Path(sys.argv[1])/'U_PWS_v2.fxsxml')
fx.find('Mesh').set('file','YF_Wheel.gr2')
fx.find('TimedTrigger').set('file','YF_Wheel.ftsxml')
for node in fx.findall('Animation'):
    key={'1400':'Run','1120':'Charge','1440':'Stop'}.get(node.get('ec'))
    if key:node.set('file','YF_Wheel_'+key+'.gr2')
for i in range(8):
    ET.SubElement(fx.find('BoneUsage'),'Bone',name='YF_Paddle_%02d'%i)
fx.write(out/'YF_Wheel.fxsxml')
tr=ET.parse('work/fx_triggers_u_venetian_galleass.ftsxml')
events=tr.find('triggers')
seq=max(int(t.get('id')) for t in events)
# One sustained small surface wake on each side. Keep the stock stern wake.
for ec,duration in [('1400','1.33333'),('1120','0.66666')]:
    for j in (6,7):
        seq+=1
        ET.SubElement(events,'trigger',type='FTimedTriggerEffect',id=str(seq),
            time='0',duration=duration,repeat='0',ec=ec,track='2',tier='0',
            event='ART_DEF_VEFFECT_WAKE_TRAIL_SM_01',bone='YF_Paddle_%02d'%j)
tr.write(out/'YF_Wheel.ftsxml')
sql="UPDATE ArtDefine_UnitMemberInfos SET Model='YF_Wheel.fxsxml' WHERE Type='ART_DEF_UNIT_MEMBER_SP_U_PWS';"
(out/'Wheel.sql').write_text(sql)
db=sqlite3.connect(':memory:')
db.executescript("CREATE TABLE ArtDefine_UnitMemberInfos(Type,Model); INSERT INTO ArtDefine_UnitMemberInfos VALUES ('ART_DEF_UNIT_MEMBER_SP_U_PWS','old'),('ART_DEF_UNIT_MEMBER_SP_FEIHUCHUAN','keep');"+sql)
assert list(db.execute('SELECT Model FROM ArtDefine_UnitMemberInfos'))==[('YF_Wheel.fxsxml',),('keep',)]
mod=ET.fromstring("""<Mod id="9e42733b-3965-4c37-8d7c-4f142b106582" version="1">
<Properties><Name>岳飞 · 车船水轮测试</Name><Description>车船明轮动画及水花测试，需新宋王朝 - 岳飞。</Description><Authors>YueFei</Authors><AffectsSavedGames>1</AffectsSavedGames><SupportsSinglePlayer>1</SupportsSinglePlayer><ReloadUnitSystem>1</ReloadUnitSystem></Properties>
<Dependencies><Mod id="0e5badb6-7ca9-4ca6-a4a5-6d3d942f46dd" minversion="6" maxversion="999" title="新宋王朝 - 岳飞"/></Dependencies>
<References><Mod id="0e5badb6-7ca9-4ca6-a4a5-6d3d942f46dd" minversion="6" maxversion="999" title="新宋王朝 - 岳飞"/></References><Blocks/><Files/><Actions><OnModActivated><UpdateDatabase>Wheel.sql</UpdateDatabase></OnModActivated></Actions></Mod>""")
for f in sorted(out.iterdir()):
    if f.suffix in ['.gr2','.fxsxml','.ftsxml','.sql']:
        ET.SubElement(mod.find('Files'),'File',{'import':str(int(f.suffix!='.sql')),'md5':hashlib.md5(f.read_bytes()).hexdigest().upper()}).text=f.name
assert len(mod.find('Files'))==7
ET.ElementTree(mod).write(out/'YueFei Paddle Wheel (v 1).modinfo',encoding='utf-8',xml_declaration=True)
for f in out.iterdir():
    if f.suffix.endswith('xml') or f.suffix=='.modinfo': ET.parse(f)
