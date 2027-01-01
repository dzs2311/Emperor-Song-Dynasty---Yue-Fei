using System;using System.IO;using System.Linq;using System.Collections.Generic;using System.Runtime.InteropServices;
using Firaxis.Framework;using Firaxis.Framework.Granny;using NexusBuddy.GrannyWrappers;using NexusBuddy.GrannyInfos;
unsafe class Ship{
static string str(int ptr){return Marshal.PtrToStringAnsi((IntPtr)ptr);}
[STAThread]static void Main(string[] args){try{Available.Startup("Civ5");Context.Add(new GrannyContext()); Context.Add(new ProjectConfig());
var ctx=Context.Get<GrannyContext>();ctx.LoadStringDatabase(Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"unitmodels_stringdatabase.gsd"));
var file=ctx.LoadGrannyFile(args[0]);var model=file.Models[0];var sk=model.Skeleton;
var mesh=new GrannyMeshWrapper(file.Meshes.First());var info=mesh.getMeshInfo();
bool tiger=Path.GetFileName(args[0]).IndexOf("Small",StringComparison.OrdinalIgnoreCase)>=0 ||
 Path.GetFileName(args[0]).Contains("Feihu");
int axes=tiger?2:6;
const int bands=8;
int movers=axes+bands;
string output=tiger?"YF_FeihuTeak":"../output/YF_Wheel";
int sourceCount=tiger?6766:47053;
int coverCount=tiger?0:288;
string[] clips=tiger?new[]{"Run","Stop"}:new[]{"Run","Charge","Stop"};
if(info.vertices.Count!=(args.Length>1 && args[1]=="check"?sourceCount-File.ReadAllLines("skip.txt").Length+File.ReadAllLines("frame.txt").Length+File.ReadAllLines("foam.txt").Length:sourceCount) || info.bytesPerVertex!=40 || sk.Bones[1].Name!="Bone_Root")throw new Exception("unexpected hull");
if(args.Length==1){
 File.WriteAllLines("pts",info.vertices.Select(v=>string.Join(" ",v.position)));
 File.WriteAllLines("tri",info.triangles.Select(t=>string.Join(" ",t)));return;
}
if(args[1]=="check"){
 if(info.boneBindings.Count!=movers+2||info.vertices.Count(v=>v.boneIndices[0]>=2&&v.boneIndices[0]<axes+2)!=File.ReadAllLines("rig.txt").Take(axes).Sum(l=>l.Split(' ').Length-3))throw new Exception("weights");
 File.WriteAllLines("normals.txt",info.vertices.Select(v=>string.Join(" ",v.normal.Concat(v.uv))));
 if(mesh.getNumMaterialBindings()!=1 || mesh.getGroup0TriCount()*3!=mesh.getNumIndices16()+mesh.getNumIndices())throw new Exception("topology");
 Bind(file.Meshes.First().MaterialBindings[0],"YF_PaddleTeak.dds",false);
 File.WriteAllLines("faces.txt",info.triangles.Select(t=>string.Join(" ",t)));
 File.WriteAllLines("vertices.txt",info.vertices.Select(v=>string.Join(" ",v.position)));
 var lines=File.ReadAllLines("rig.txt");
 foreach(var key in clips){
 var anim=ctx.LoadGrannyFile(Path.GetFullPath(output+"_"+key+".gr2")).Animations[0];
 if(key=="Run"){
  using(var stream=new StreamWriter("motion.txt")){
   for(int j=0;j<40;j++)foreach(string bone in new[]{"Bone_Root","YF_Paddle_00"})
    stream.WriteLine(string.Join(" ",anim.SampleBone(model,bone,anim.Duration*j/40f)));
  }
 }
 using(var stream=new StreamWriter("spray_"+key+".txt")){
  for(int j=0;j<40;j++)for(int i=0;i<bands;i++){
   var sample=anim.SampleBone(model,"YF_Foam_"+i,anim.Duration*j/40f);
   stream.WriteLine(string.Join(" ",sample.Skip(12).Take(3)));
  }
 }
 double error=0;
 for(int j=0;j<48;j+=4){
 float time=anim.Duration*j/48f;
 var r=anim.SampleBone(model,"Bone_Root",time);for(int i=0;i<axes;i++){
 var a=anim.SampleBone(model,"YF_Paddle_"+i.ToString("D2"),time);
 var pos=lines[i].Split(' ').Take(3).Select(float.Parse).ToArray();
 double u=j/48.0,angle=Math.PI*(key=="Stop"?0.5*u*(2-u):2*u);
 for(int c=0;c<3;c++){
 double expected=r[12+c]+(pos[1]+sk.Bones[1].InverseWorldTransform[13])*r[4+c]+pos[2]*r[8+c];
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
if(rig.Length!=axes+2 || mesh.getNumBoneBindings()!=2)throw new Exception("binding count");
byte* bones=expand(w.getBonesPtr(),nb,movers+2,152);w.setNumBones(nb+movers+2);
byte* bindings=expand(mesh.getBoneBindingsPtr(),2,movers,36);mesh.setNumBoneBindings(movers+2);
byte* raw=*(byte**)mesh.getVerticesPtr();
for(int i=0;i<axes+2;i++){
 byte* b=bones+152*(nb+i);*(int*)b=name(i);*(int*)(b+4)=1;*(int*)(b+8)=1;
 float* p=(float*)(b+12);p[6]=p[7]=p[11]=p[15]=1;
 var inv=sk.Bones[1].InverseWorldTransform;
 for(int j=0;j<16;j++)p[16+j]=inv[j];
 for(int j=0;j<3;j++){
  p[j]=(tiger?inv[12+j]:0)+rig[i][0]*inv[j]+rig[i][1]*inv[4+j]+rig[i][2]*inv[8+j];
  p[28+j]-=p[j];
 }
 p[32]=1;
 if(i>=axes)continue;
 int* bind=(int*)(bindings+36*(2+i));*bind=name(i);
 for(int j=1;j<=6;j++)((float*)bind)[j]=(j<=3?-1:1)*(j%3==1?(tiger?60:58):(tiger?18:12));

}
// Follow World instead of Bone_Root so the waterline does not roll with the hull.
for(int i=0;i<bands;i++){
 byte* b=bones+152*(nb+axes+2+i);
 *(int*)b=label("YF_Foam_"+i);*(int*)(b+4)=0;*(int*)(b+8)=1;
 float* p=(float*)(b+12);
 p[2]=-18;p[6]=p[7]=p[11]=p[15]=p[16]=p[21]=p[26]=p[31]=p[32]=1;
 p[30]=18;
 int* bind=(int*)(bindings+36*(axes+2+i));*bind=*(int*)b;
 for(int k=1;k<=6;k++)((float*)bind)[k]=(k<=3?-1:1)*100;
}
// Reclaim original wheel slots, then append the remaining quads.
var frame=File.ReadLines("frame.txt").Concat(File.ReadLines("foam.txt")).ToArray();
if(frame.Length%4!=0 || mesh.getGroup0TriCount()!=info.triangles.Count)throw new Exception("topology");
int nv=info.vertices.Count,ni=info.triangles.Count*3,extra=frame.Length/4*6;
var pool=File.ReadAllLines("skip.txt").Select(int.Parse).ToArray();
int added=frame.Length-pool.Length;
raw=expand(mesh.getVerticesPtr(),nv,added,40);
mesh.setNumVertices(nv+added);
var cover=File.ReadAllLines("cover.txt").Select(int.Parse).ToArray();
var panels=File.ReadAllLines("panels.txt");
var removed=new HashSet<int>(cover);
if(removed.Count!=coverCount || panels.Length!=coverCount || cover.Any(i=>i<0||i>=nv))throw new Exception("cover layout");
removed.UnionWith(File.ReadAllLines("skip.txt").Select(int.Parse));
var targets=cover.Concat(pool).Concat(Enumerable.Range(nv,added)).ToArray();
var rows=panels.Concat(frame).ToArray();
for(int i=0;i<rows.Length;i++){
 var row=rows[i].Split(' ').Select(float.Parse).ToArray();
 float* dst=(float*)(raw+40*targets[i]);
 for(int k=0;k<8;k++)dst[k<3?k:k+2]=row[k];
 ((int*)dst)[3]=255; ((int*)dst)[4]=row.Length==9?(int)row[8]:(tiger?1:0);
}
bool shorts=mesh.getNumIndices16()==ni;
if(!shorts && mesh.getNumIndices()!=ni)throw new Exception("index format");
var faces=new List<int>();
foreach(var face in info.triangles){
 int count=face.Count(v=>removed.Contains(v));
 if(count==0)faces.AddRange(face);
 else if(count!=3)throw new Exception("shared hull vertex");
}
int[] corners={0,1,2,0,2,3};
for(int i=0;i<targets.Length;i+=4)
 foreach(int k in corners)faces.Add(targets[i+k]);

extra=faces.Count-ni;
if(faces.Max()>=65536)throw new Exception("index capacity");
byte* idx=expand(shorts?mesh.getIndices16Ptr():mesh.getIndicesPtr(),ni,Math.Max(extra,0),shorts?2:4);
for(int i=0;i<faces.Count;i++){
 if(shorts)((ushort*)idx)[i]=(ushort)faces[i];else ((int*)idx)[i]=faces[i];
}
if(shorts)mesh.setNumIndices16(ni+extra);else mesh.setNumIndices(ni+extra);
// One draw group. The original hull occupies the left half, oak repeats on the right.
mesh.setGroup0TriCount(faces.Count/3);
for(int i=0;i<nv+added;i++){
 float* vert=(float*)(raw+40*i);
 vert[8]=raw[40*i+16]>=2?.5f+.25f*vert[8]:Math.Min(tiger?.49975f:1f,Math.Max(.00025f,.5f*vert[8]));
 if(raw[40*i+16]>=2)vert[9]*=.5f;
}
Bind(file.Meshes.First().MaterialBindings[0],"YF_PaddleTeak.dds",true);
file.Filename=Path.GetFullPath(output+".gr2");file.Source="Tool";file.Save();
int clip=0;
foreach(var path in args.Skip(1)){
 var af=ctx.LoadGrannyFile(Path.GetFullPath(path));var fw=new GrannyFileWrapper(af);
 int* an=(int*)**(int**)fw.getAnimationsPtr();int* tg=(int*)*(int*)an[5];
 float duration=af.Animations[0].Duration;
 int ct=tg[3];int* tr=(int*)expand((IntPtr)(tg+4),ct,movers,32);tg[3]+=movers;
 int identity=0;
 for(int i=0;i<ct;i++)if(*(byte*)tr[i*8+7]==2)identity=tr[i*8+6];
 if(identity==0)throw new Exception("missing identity");
 int schema=curveSchema(identity);
 for(int i=0;i<axes;i++){
  int* t=tr+8*(ct+i);*t=name(i);
  float* p=(float*)(bones+152*(nb+i)+12);
  t[2]=t[4]=schema;t[5]=curve(2,3,duration,p,clips[clip]=="Stop"?2:clip);t[3]=curve(49,4,duration,p,clips[clip]=="Stop"?2:clip);
  t[6]=identity;t[7]=(int)zero(4);*(int*)t[7]=2+(9<<16);
 }
 for(int i=0;i<bands;i++){
  int* t=tr+8*(ct+axes+i);*t=label("YF_Foam_"+i);
  t[2]=t[6]=identity;
  t[3]=(int)zero(4);*(int*)t[3]=2+(4<<16);
  t[7]=(int)zero(4);*(int*)t[7]=2+(9<<16);
  t[4]=schema;t[5]=spray(duration,i,clips[clip],tiger);
 }
 af.Filename=Path.GetFullPath(output+"_"+clips[clip]+".gr2");af.Source="Tool";af.Save();
 Console.WriteLine(af.Filename+" "+duration);clip++;
}
}catch(Exception e){Console.WriteLine(e);Environment.Exit(1);}}
static void Bind(IGrannyMaterial mat,string tex,bool write){
 for(int i=0;i<mat.GetParameterSetCount();i++){
  var ps=mat.GetParameterSet(i);
  if(!(ps.GetParameterValue("BaseTextureMap") is string))continue;
  if(write)ps.SetParameterValue("BaseTextureMap",tex);
  if(ps.GetParameterValue("BaseTextureMap") as string==tex){Console.WriteLine(tex);return;}
 }
 throw new Exception("texture binding "+tex);
}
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
// Staggered arcs rise just above the surface. Reset each arc below water.
static int spray(float duration,int band,string clip,bool tiger){
 const int n=97;
 float* origin=(float*)zero(12);
 int ptr=curve(n,3,duration,origin,0);
 float* values=(float*)((int*)ptr)[4];
 for(int j=0;j<n;j++){
  double u=j/(double)(n-1);
  double t=(u*(clip=="Stop"?1:3)+(band%4)*.25+(band>=4?.125:0))%1;
  double speed=clip=="Charge"?1.25:1;
  double fade=clip=="Stop"?Math.Pow(u,2)*18:0;
  values[3*j]=(float)((band>=4?1:-1)*(t-.5)*2.4);
  values[3*j+1]=(float)((t-.5)*(tiger?14:10));
  values[3*j+2]=(float)(speed*(1.36-13*(t-.5)*(t-.5))-fade);
 }
 return ptr;
}
static int curve(int n,int dim,float duration,float* p,int clip){
 int* d=(int*)zero(20);d[0]=257;d[1]=n;d[3]=n*dim;
 float* k=(float*)zero(4*n);float* c=(float*)zero(4*n*dim);d[2]=(int)k;d[4]=(int)c;
 for(int j=0;j<n;j++){
  double u=(double)j/(n-1);k[j]=(float)(duration*u);
  if(dim==3){for(int m=0;m<3;m++)c[j*3+m]=p[m];continue;}
  double a=Math.PI*(clip==2?.25*u*(2-u):u);
  c[j*4]=(float)Math.Sin(a);c[j*4+3]=(float)Math.Cos(a);
 }
 return (int)d;
}
}
