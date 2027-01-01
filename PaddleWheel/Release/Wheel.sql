CREATE TRIGGER IF NOT EXISTS YF_Guard_OnInsert AFTER INSERT ON ArtDefine_UnitMemberInfos
WHEN NEW.Type='ART_DEF_UNIT_MEMBER_SP_U_PWS'
BEGIN
 UPDATE ArtDefine_UnitMemberInfos SET Model='YF_Slim12.fxsxml' WHERE Type=NEW.Type;
END;
UPDATE ArtDefine_UnitMemberInfos SET Model='YF_Slim12.fxsxml' WHERE Type='ART_DEF_UNIT_MEMBER_SP_U_PWS';
