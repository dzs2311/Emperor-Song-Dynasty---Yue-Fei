using System;using System.IO;using System.Linq;using System.Collections.Generic;using System.Runtime.InteropServices;
using Firaxis.Framework;using Firaxis.Framework.Granny;using NexusBuddy.GrannyWrappers;using NexusBuddy.GrannyInfos;
unsafe class Ship{
static string str(int ptr){return Marshal.PtrToStringAnsi((IntPtr)ptr);}
[STAThread]static void Main(string[] args){try{Available.Startup("Civ5");Context.Add(new GrannyContext()); Context.Add(new ProjectConfig());
var ctx=Context.Get<GrannyContext>();ctx.LoadStringDatabase(Path.GetFullPath("unitmodels_stringdatabase.gsd"));
var file=ctx.LoadGrannyFile(args[0]);var model=file.Models[0];var sk=model.Skeleton;
var mesh=new GrannyMeshWrapper(file.Meshes.First());var info=mesh.getMeshInfo();
if(info.vertices.Count!=(args.Length>1 && args[1]=="check"?47053+File.ReadAllLines("frame.txt").Length:47053) || info.bytesPerVertex!=40 || sk.Bones[1].Name!="Bone_Root")throw new Exception("unexpected hull");
if(args.Length==1){
 File.WriteAllLines("pts",info.vertices.Select(v=>string.Join(" ",v.position)));
 File.WriteAllLines("tri",info.triangles.Select(t=>string.Join(" ",t)));return;
}
if(args[1]=="check"){
 if(info.boneBindings.Count!=8||info.vertices.Count(v=>v.boneIndices[0]>=2)!=File.ReadAllLines("rig.txt").Take(6).Sum(l=>l.Split(' ').Length-3))throw new Exception("weights");
 File.WriteAllLines("normals.txt",info.vertices.Select(v=>string.Join(" ",v.normal.Concat(v.uv))));
  // NexusBuddy getMeshInfo exposes only group zero. Read both draw groups.
 int* top=*(int**)mesh.getPrimaryTopologyPtr();int* grp=(int*)top[1];
 int total=mesh.getNumIndices16()+mesh.getNumIndices();
 if(top[0]!=2||grp[3]!=1||grp[4]!=grp[2]||3*(grp[2]+grp[5])!=total)throw new Exception("groups");
 using(var stream=new StreamWriter("faces.txt")){
  for(int i=0;i<total;i++){
   int id=mesh.getNumIndices16()>0?(*(ushort**)mesh.getIndices16Ptr())[i]:(*(int**)mesh.getIndicesPtr())[i];
   if((info.vertices[id].boneIndices[0]>=2)!=(i>=grp[4]*3))throw new Exception("wrong draw group");
   stream.Write(id+(i%3==2?"\n":" "));
  }
 }File.WriteAllLines("vertices.txt",info.vertices.Select(v=>string.Join(" ",v.position)));
 var oak=file.Meshes.First().MaterialBindings[1];
 if(!Enumerable.Range(0,oak.GetParameterSetCount()).Any(i=>oak.GetParameterSet(i).GetParameterValue("BaseTextureMap") as string=="YF_Oak.dds"))throw new Exception("oak texture");
 Console.WriteLine("Oak material OK "+mesh.getGroup0TriCount()+" + "+grp[5]);
 var lines=File.ReadAllLines("rig.txt");
 foreach(var key in new[]{"Run","Charge","Stop"}){
 var anim=ctx.LoadGrannyFile(Path.GetFullPath("../output/YF_Wheel_"+key+".gr2")).Animations[0];
 double error=0;
 for(int j=0;j<48;j+=4){
 float time=anim.Duration*j/48f;
 var r=anim.SampleBone(model,"Bone_Root",time);for(int i=0;i<6;i++){
 var a=anim.SampleBone(model,"YF_Paddle_"+i.ToString("D2"),time);
 var pos=lines[i].Split(' ').Take(3).Select(float.Parse).ToArray();
 double u=j/48.0,angle=Math.PI*(key=="Stop"?u*(2-u):4*u);
 for(int c=0;c<3;c++){
 double expected=r[12+c]+pos[1]*r[4+c]+pos[2]*r[8+c];
 error=Math.Max(error,Math.Abs(a[12+c]-expected));
 error=Math.Max(error,Math.Abs(a[4+c]-Math.Cos(angle)*r[4+c]-Math.Sin(angle)*r[8+c]));
 }
 }
 }Console.WriteLine(key+" max error "+error);
 if(!(error<0.01))throw new Exception("axis mismatch");
 }return;
}
var rig=File.ReadAllLines("rig.txt").Select(l=>l.Split(' ').Select(float.Parse).ToArray()).ToArray();
var w=new GrannySkeletonWrapper(sk);int nb=w.getNumBones();
if(rig.Length!=8 || mesh.getNumBoneBindings()!=2)throw new Exception("binding count");
byte* bones=expand(w.getBonesPtr(),nb,8,152);w.setNumBones(nb+8);
byte* bindings=expand(mesh.getBoneBindingsPtr(),2,6,36);mesh.setNumBoneBindings(8);
byte* raw=*(byte**)mesh.getVerticesPtr();
foreach(string line in File.ReadLines("shape.txt")){
 var row=line.Split(' ').Select(float.Parse).ToArray();
 int id=(int)row[0];
 if(id<0||id>=47053)throw new Exception("shape");
 for(int k=0;k<3;k++)((float*)(raw+40*id))[k]=row[k+1];
}
foreach(string line in File.ReadLines("paint.txt")){
 var uv=line.Split(' ').Select(float.Parse).ToArray();
 int id=(int)uv[0];
 if(id<0||id>=47053)throw new Exception("uv");
 float* vertex=(float*)(raw+40*id);
 double nx=vertex[5]*1.75/uv[4],ny=vertex[6],nz=vertex[7];
 double length=Math.Sqrt(nx*nx+ny*ny+nz*nz);
 if(length>0){
  vertex[5]=(float)(nx/length);
  vertex[6]=(float)((ny*Math.Cos(uv[3])-nz*Math.Sin(uv[3]))/length);
  vertex[7]=(float)((ny*Math.Sin(uv[3])+nz*Math.Cos(uv[3]))/length);
 }
 vertex[8]=uv[1];vertex[9]=uv[2];
}
for(int i=0;i<8;i++){
 byte* b=bones+152*(nb+i);*(int*)b=name(i);*(int*)(b+4)=1;*(int*)(b+8)=1;
 float* p=(float*)(b+12);p[6]=p[7]=p[11]=p[15]=1;
 var inv=sk.Bones[1].InverseWorldTransform;
 for(int j=0;j<16;j++)p[16+j]=inv[j];
 for(int j=0;j<3;j++){
  p[j]=rig[i][0]*inv[j]+rig[i][1]*inv[4+j]+rig[i][2]*inv[8+j];
  p[28+j]-=p[j];
 }
 p[32]=1;
 if(i>=6)continue;
 int* bind=(int*)(bindings+36*(2+i));*bind=name(i);
 for(int j=1;j<=6;j++)((float*)bind)[j]=(j<=3?-1:1)*(j%3==1?58:12);
 foreach(int id in rig[i].Skip(3).Select(x=>(int)x)){
  if(id<0||id>=47053||raw[40*id+12]!=255||raw[40*id+16]!=0)throw new Exception("bad weight "+id);
  raw[40*id+16]=(byte)(2+i);
 }
}
// New quads share the hull material and root binding. Keep both source index formats.
var frame=File.ReadAllLines("frame.txt");
if(frame.Length%4!=0 || mesh.getGroup0TriCount()!=info.triangles.Count)throw new Exception("topology");
int nv=info.vertices.Count,ni=info.triangles.Count*3,extra=frame.Length/4*6;
raw=expand(mesh.getVerticesPtr(),nv,frame.Length,40);
mesh.setNumVertices(nv+frame.Length);
var cover=File.ReadAllLines("cover.txt").Select(int.Parse).ToArray();
var panels=File.ReadAllLines("panels.txt");
var removed=new HashSet<int>(cover);
if(removed.Count!=288 || panels.Length!=288 || cover.Any(i=>i<0||i>=nv))throw new Exception("cover layout");
removed.UnionWith(File.ReadAllLines("skip.txt").Select(int.Parse));
var targets=cover.Concat(Enumerable.Range(nv,frame.Length)).ToArray();
var rows=panels.Concat(frame).ToArray();
for(int i=0;i<rows.Length;i++){
 var row=rows[i].Split(' ').Select(float.Parse).ToArray();
 float* dst=(float*)(raw+40*targets[i]);
 for(int k=0;k<8;k++)dst[k<3?k:k+2]=row[k];
 ((int*)dst)[3]=255; ((int*)dst)[4]=0;
}
bool shorts=mesh.getNumIndices16()==ni;
if(!shorts && mesh.getNumIndices()!=ni)throw new Exception("index format");
var faces=new List<int>();var timber=new List<int>();
foreach(var face in info.triangles){
 int count=face.Count(v=>removed.Contains(v));
 if(count==0){if(raw[40*face[0]+16]>=2)timber.AddRange(face);else faces.AddRange(face);}
 else if(count!=3)throw new Exception("shared hull vertex");
}
int[] corners={0,1,2,0,2,3};
for(int i=0;i<targets.Length;i+=4)
 foreach(int k in corners)faces.Add(targets[i+k]);
int hullCount=faces.Count/3;
faces.AddRange(timber);
extra=faces.Count-ni;
if(faces.Max()>=65536)throw new Exception("index capacity");
byte* idx=expand(shorts?mesh.getIndices16Ptr():mesh.getIndicesPtr(),ni,Math.Max(extra,0),shorts?2:4);
for(int i=0;i<faces.Count;i++){
 if(shorts)((ushort*)idx)[i]=(ushort)faces[i];else ((int*)idx)[i]=faces[i];
}
if(shorts)mesh.setNumIndices16(ni+extra);else mesh.setNumIndices(ni+extra);
// Add a separate draw group so the wheel UVs never sample the hull atlas.
File.Copy(args[0],"donor.gr2",true);
var donor=ctx.LoadGrannyFile(Path.GetFullPath("donor.gr2"));
var mat=donor.Meshes.First().MaterialBindings[0];mat.Name="YF_Oak";
for(int i=0;i<mat.GetParameterSetCount();i++){
 var ps=mat.GetParameterSet(i);
 if(ps.GetParameterValue("BaseTextureMap") is string)ps.SetParameterValue("BaseTextureMap","YF_Oak.dds");
 if(ps.GetParameterValue("SREFMap") is string)ps.SetParameterValue("SREFMap","blacksref_sref.dds");
}
var dm=new GrannyMeshWrapper(donor.Meshes.First());
int ptr=**(int**)dm.getMaterialBindingsPtr();
var wrapper=new GrannyFileWrapper(file);
int nm=wrapper.getNumMaterials();
int* materials=(int*)expand(wrapper.getMaterialsPtr(),nm,1,4);
materials[nm]=ptr;wrapper.setNumMaterials(nm+1);
if(mesh.getNumMaterialBindings()!=1)throw new Exception("source material");
int* mb=(int*)expand(mesh.getMaterialBindingsPtr(),1,1,4);
mb[1]=ptr;mesh.setNumMaterialBindings(2);
int* topo=*(int**)mesh.getPrimaryTopologyPtr();
int* groups=(int*)expand((IntPtr)(topo+1),1,1,12);
topo[0]=2;groups[2]=hullCount;groups[3]=1;groups[4]=hullCount;groups[5]=timber.Count/3;
GC.KeepAlive(donor);
file.Filename=Path.GetFullPath("../output/YF_Wheel.gr2");file.Source="Tool";file.Save();GC.KeepAlive(donor);
int clip=0;
foreach(var path in args.Skip(1)){
 var af=ctx.LoadGrannyFile(Path.GetFullPath(path));var fw=new GrannyFileWrapper(af);
 int* an=(int*)**(int**)fw.getAnimationsPtr();int* tg=(int*)*(int*)an[5];
 float duration=af.Animations[0].Duration;
 int ct=tg[3];int* tr=(int*)expand((IntPtr)(tg+4),ct,6,32);tg[3]+=6;
 int identity=0;
 for(int i=0;i<ct;i++)if(*(byte*)tr[i*8+7]==2)identity=tr[i*8+6];
 if(identity==0)throw new Exception("missing identity");
 int schema=curveSchema(identity);
 for(int i=0;i<6;i++){
  int* t=tr+8*(ct+i);*t=name(i);
  float* p=(float*)(bones+152*(nb+i)+12);
  t[2]=t[4]=schema;t[5]=curve(2,3,duration,p,clip);t[3]=curve(49,4,duration,p,clip);
  t[6]=identity;t[7]=(int)zero(4);*(int*)t[7]=2+(9<<16);
 }
 af.Filename=Path.GetFullPath("../output/YF_Wheel_"+new[]{"Run","Charge","Stop"}[clip]+".gr2");af.Source="Tool";af.Save();
 Console.WriteLine(af.Filename+" "+duration);clip++;
}
}catch(Exception e){Console.WriteLine(e);Environment.Exit(1);}}
static int label(string s){return (int)Marshal.StringToHGlobalAnsi(s);}
static int name(int i){return label("YF_Paddle_"+i.ToString("D2"));}
static byte* zero(int n){byte* p=(byte*)Marshal.AllocHGlobal(n);for(int j=0;j<n;j++)p[j]=0;return p;}
static byte* expand(IntPtr addr,int count,int extra,int stride){
 byte* a=*(byte**)addr;byte* b=zero((count+extra)*stride);
 for(int j=0;j<count*stride;j++)b[j]=a[j];*(byte**)addr=b;return b;
}
// Granny 32-bit DaK32fC32f, degree one, explicit knots and float controls.
static int curveSchema(int identity){
 int* s=(int*)zero(160);int* real=(int*)zero(64);real[0]=10;real[1]=label("Real32");
 s[0]=1;s[1]=label("CurveDataHeader_DaK32fC32f");s[2]=((int*)identity)[2];
 s[8]=15;s[9]=label("Padding");s[16]=s[24]=3;s[17]=label("Knots");s[25]=label("Controls");s[18]=s[26]=(int)real;
 return (int)s;
}
static int curve(int n,int dim,float duration,float* p,int clip){
 int* d=(int*)zero(20);d[0]=257;d[1]=n;d[3]=n*dim;
 float* k=(float*)zero(4*n);float* c=(float*)zero(4*n*dim);d[2]=(int)k;d[4]=(int)c;
 for(int j=0;j<n;j++){
  double u=(double)j/(n-1);k[j]=(float)(duration*u);
  if(dim==3){for(int m=0;m<3;m++)c[j*3+m]=p[m];continue;}
  double a=Math.PI*(clip==0?2*u:clip==1?2*u:0.5*u*(2-u));
  c[j*4]=(float)Math.Sin(a);c[j*4+3]=(float)Math.Cos(a);
 }
 return (int)d;
}
}
