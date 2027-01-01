from pathlib import Path
import sqlite3,hashlib,xml.etree.ElementTree as ET,shutil
src=Path('output')
out=Path('Release')
out.mkdir(exist_ok=True)
mf=next(src.glob('*.modinfo'))
mod=ET.parse(mf)
mod.find('Properties/Name').text='岳飞 · 车船水轮测试（深浅木纹十二叶）'
sql="""CREATE TRIGGER IF NOT EXISTS YF_Guard_OnInsert AFTER INSERT ON ArtDefine_UnitMemberInfos
WHEN NEW.Type='ART_DEF_UNIT_MEMBER_SP_U_PWS'
BEGIN
 UPDATE ArtDefine_UnitMemberInfos SET Model='YF_Slim12.fxsxml' WHERE Type=NEW.Type;
END;
UPDATE ArtDefine_UnitMemberInfos SET Model='YF_Slim12.fxsxml' WHERE Type='ART_DEF_UNIT_MEMBER_SP_U_PWS';
"""
for early in (False,True):
 db=sqlite3.connect(':memory:')
 db.execute('CREATE TABLE ArtDefine_UnitMemberInfos(Type,Model)')
 base="INSERT INTO ArtDefine_UnitMemberInfos VALUES ('ART_DEF_UNIT_MEMBER_SP_U_PWS','old'),('ART_DEF_UNIT_MEMBER_SP_FEIHUCHUAN','keep');"
 db.executescript(sql+base if early else base+sql)
 assert db.execute('SELECT Model FROM ArtDefine_UnitMemberInfos').fetchall()==[('YF_Slim12.fxsxml',),('keep',)]
for node in mod.findall('Files/File'):
 f=src/node.text
 target=out/f.name.replace('YF_Wheel','YF_Slim12')
 if f.suffix=='.sql':target.write_text(sql)
 elif f.suffix=='.fxsxml':target.write_text(f.read_text().replace('YF_Wheel','YF_Slim12'))
 else:shutil.copyfile(f,target)
 node.text=target.name
 node.set('md5',hashlib.md5(target.read_bytes()).hexdigest().upper())
oak=out/'YF_Oak.dds'
shutil.copyfile('work/YF_Oak.dds',oak)
ET.SubElement(mod.find('Files'),'File',{'import':'1','md5':hashlib.md5(oak.read_bytes()).hexdigest().upper()}).text=oak.name
actor=out/'YF_Slim12.fxsxml'
fx=ET.parse(actor)
fx.getroot().insert(1,ET.Element('Texture',file=oak.name))
fx.getroot()[1].tail='\n\t'
fx.write(actor)
actor.write_bytes(actor.read_bytes().replace(b'\r\n',b'\n'))
for entry in mod.findall('Files/File'):
 if entry.text==actor.name:entry.set('md5',hashlib.md5(actor.read_bytes()).hexdigest().upper())
mod.write(out/mf.name,encoding='utf-8',xml_declaration=True)
manifest=out/mf.name
manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
for n in ET.parse(out/'YF_Slim12.fxsxml').iter():
 f=n.get('file','')
 if f.startswith('YF_'):assert (out/f).is_file()
print('SQL and resources OK')
