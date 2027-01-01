from pathlib import Path
import sqlite3,hashlib,xml.etree.ElementTree as ET,shutil
src=Path('output')
out=Path('Release')
out.mkdir(exist_ok=True)
mf=next(src.glob('*.modinfo'))
mod=ET.parse(mf)
mod.find('Properties/Name').text='岳飞 · 车船水轮测试（朱红双轮圈长桨版）'
sql="""CREATE TRIGGER IF NOT EXISTS YF_Guard_OnInsert AFTER INSERT ON ArtDefine_UnitMemberInfos
WHEN NEW.Type='ART_DEF_UNIT_MEMBER_SP_U_PWS'
BEGIN
 UPDATE ArtDefine_UnitMemberInfos SET Model='YF_Teak12.fxsxml' WHERE Type=NEW.Type;
END;
UPDATE ArtDefine_UnitMemberInfos SET Model='YF_Teak12.fxsxml' WHERE Type='ART_DEF_UNIT_MEMBER_SP_U_PWS';
"""
sql+=sql.replace('YF_Guard_OnInsert','YF_Tiger_OnInsert').replace('SP_U_PWS','SP_FEIHUCHUAN').replace('YF_Teak12','YF_FeihuTeak')
for early in (False,True):
 db=sqlite3.connect(':memory:')
 db.execute('CREATE TABLE ArtDefine_UnitMemberInfos(Type,Model)')
 base="INSERT INTO ArtDefine_UnitMemberInfos VALUES ('ART_DEF_UNIT_MEMBER_SP_U_PWS','old'),('ART_DEF_UNIT_MEMBER_SP_FEIHUCHUAN','keep');"
 db.executescript(sql+base if early else base+sql)
 assert db.execute('SELECT Model FROM ArtDefine_UnitMemberInfos').fetchall()==[('YF_Teak12.fxsxml',),('YF_FeihuTeak.fxsxml',)]
for node in mod.findall('Files/File'):
 f=src/node.text
 target=out/f.name.replace('YF_Wheel','YF_Teak12')
 if f.suffix=='.sql':target.write_text(sql)
 elif f.suffix=='.fxsxml':target.write_text(f.read_text().replace('YF_Wheel','YF_Teak12'))
 else:shutil.copyfile(f,target)
 node.text=target.name
 node.set('md5',hashlib.md5(target.read_bytes()).hexdigest().upper())
models=Path('../Emperor Song Dynasty - Yue Fei/Art/Units/Models/PWS')
shutil.copyfile(next(models.glob('*diff*.dds')),out/'YF_FeihuTeak.dds')
shutil.copyfile('work/YF_FeihuTeak.gr2',out/'YF_FeihuTeak.gr2')
shutil.copyfile('work/YF_PaddleTeak.dds',out/'YF_PaddleTeak.dds')
for name,path,texture in [('YF_Teak12',out/'YF_Teak12.fxsxml','YF_PaddleTeak.dds'),('YF_FeihuTeak',models/'PWS_Chinese_Small.fxsxml','YF_FeihuTeak.dds')]:
 actor=out/(name+'.fxsxml')
 fx=ET.parse(path)
 fx.find('Mesh').set('file',name+'.gr2')
 fx.getroot().insert(1,ET.Element('Texture',file=texture))
 fx.getroot()[1].tail='\n\t'
 fx.write(actor)
 actor.write_bytes(actor.read_bytes().replace(b'\r\n',b'\n'))
files=mod.find('Files')
for name in ['YF_FeihuTeak.gr2','YF_FeihuTeak.fxsxml','YF_FeihuTeak.dds','YF_PaddleTeak.dds']:
 ET.SubElement(files,'File',{'import':'1'}).text=name
for entry in files:entry.set('md5',hashlib.md5((out/entry.text).read_bytes()).hexdigest().upper())
mod.write(out/mf.name,encoding='utf-8',xml_declaration=True)
manifest=out/mf.name
manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
for n in ET.parse(out/'YF_Teak12.fxsxml').iter():
 f=n.get('file','')
 if f.startswith('YF_'):assert (out/f).is_file()
print('SQL and resources OK')
