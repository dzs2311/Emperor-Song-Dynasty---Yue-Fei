$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
New-Item -ItemType Directory work,output -Force | Out-Null
$b='D:\Civ5Projects\Units\UnitExpansion\_preview\BaoChuanNative'
$m=(Resolve-Path '..\Emperor Song Dynasty - Yue Fei\Art\Units\Models\PWS').Path
$g="F:\SteamLibrary\steamapps\common\Sid Meier's Civilization V"
$env:TEMP=(Resolve-Path work).Path
$env:TMP=$env:TEMP
$env:Path="C:\ProgramData\Anaconda3\Library\bin;$env:Path"
Copy-Item "$b\*.dll","$b\NexusBuddy2.exe","$b\*.gsd" work -Force
Copy-Item "$b\Ship.exe.config" work\Wheel.exe.config -Force
& C:\ProgramData\Anaconda3\python.exe ..\..\..\CivV2k4kMod\tools\fpk.py "$g\Resource\Common\Expansion2Models.fpk" --match 'venetian_galleass.*(run.gr2|ftsxml)' --extract work
if($LASTEXITCODE){throw 'FPK'}
Set-Location work; & "$env:windir\Microsoft.NET\Framework\v4.0.30319\csc.exe" /nologo /unsafe /platform:x86 /r:NexusBuddy2.exe /r:Firaxis.Framework.dll /r:Firaxis.Framework.Granny.dll /r:Firaxis.Framework.FirePlace.dll ..\Wheel.cs
if($LASTEXITCODE){throw 'compiler'}
.\Wheel.exe "$m\U_PWS_v2.gr2"
if($LASTEXITCODE){throw 'mesh'}
py ..\parts.py
if($LASTEXITCODE){throw 'parts'}
py ..\foam.py
if($LASTEXITCODE){throw 'foam'}
.\Wheel.exe "$m\U_PWS_v2.gr2" u_venetian_galleass_run.gr2 u_venetian_galleass_charge_run.gr2 u_venetian_galleass_stop_run.gr2
if($LASTEXITCODE){throw 'export'}
.\Wheel.exe (Resolve-Path ..\output\YF_Wheel.gr2).Path check
if($LASTEXITCODE){throw 'sample'}

py ..\verify_panels.py
if($LASTEXITCODE){throw "panels"}
Set-Location ..
& C:\ProgramData\Anaconda3\python.exe ..\..\..\CivV2k4kMod\tools\fpk.py "$g\Resource\Common\UnitModels.fpk" --match 'barbarian_galley_(stop_)?run.gr2|fx_triggers_barbarian_galley.ftsxml' --extract work\feihu
if($LASTEXITCODE){throw 'galley'}
Set-Location work\feihu
..\Wheel.exe "$m\PWS_Chinese_Small.gr2"
if($LASTEXITCODE){throw 'feihu mesh'}
py ..\..\feihu.py
if($LASTEXITCODE){throw 'feihu parts'}
py ..\..\foam.py
if($LASTEXITCODE){throw 'foam'}
..\Wheel.exe "$m\PWS_Chinese_Small.gr2" barbarian_galley_run.gr2 barbarian_galley_stop_run.gr2
if($LASTEXITCODE){throw 'feihu export'}
..\Wheel.exe (Resolve-Path YF_FeihuTeak.gr2).Path check
if($LASTEXITCODE){throw 'feihu sample'}
py ..\..\verify_feihu.py
if($LASTEXITCODE){throw "feihu geometry"}
Set-Location ..\..
py verify_foam.py
if($LASTEXITCODE){throw "foam tracks"}
py package.py "$m"
if($LASTEXITCODE){throw 'package'}
py oak.py
if($LASTEXITCODE){throw 'oak'}
New-Item -ItemType Directory -Force work\bc | Out-Null
& 'D:\CIV5modtools\CivNexus6_Release-1.3.3\CivNexus6_Release-1.3.3\CivNexus6\texconv.exe' -y -f BC3_UNORM -o work\bc work\YF_Oak.dds
if($LASTEXITCODE){throw 'BC3'}
py atlas.py
if($LASTEXITCODE){throw 'atlas'}
py guard_deploy.py
if($LASTEXITCODE){throw 'release'}
