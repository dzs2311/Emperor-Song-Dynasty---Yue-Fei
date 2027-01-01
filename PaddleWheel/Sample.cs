using System;using System.IO;using System.Linq;using System.Collections.Generic;using System.Runtime.InteropServices;
using Firaxis.Framework;using Firaxis.Framework.Granny;using NexusBuddy.GrannyWrappers;using NexusBuddy.GrannyInfos;
unsafe class Ship{
static string str(int ptr){return Marshal.PtrToStringAnsi((IntPtr)ptr);}
[STAThread]static void Main(string[] args){try{Available.Startup("Civ5");Context.Add(new GrannyContext()); Context.Add(new ProjectConfig());
var ctx=Context.Get<GrannyContext>();ctx.LoadStringDatabase(Path.GetFullPath("unitmodels_stringdatabase.gsd"));
var file=ctx.LoadGrannyFile(args[0]);var model=file.Models[0];var sk=model.Skeleton;
var mesh=new GrannyMeshWrapper(file.Meshes.First());var info=mesh.getMeshInfo();
if(info.vertices.Count!=47053-19055+File.ReadAllLines("frame.txt").Length+File.ReadAllLines("foam.txt").Length || info.bytesPerVertex!=40 || sk.Bones[1].Name!="Bone_Root")throw new Exception("unexpected hull");
File.WriteAllLines("uv",info.vertices.Select(v=>string.Join(" ",v.normal.Concat(v.uv))));Console.WriteLine(info.vertices[0].uv[0]+" "+info.vertices[0].uv[1]);var anim=ctx.LoadGrannyFile(Path.GetFullPath("../output/YF_Wheel_Run.gr2")).Animations[0];
using(var f=new StreamWriter("motion.txt")){
 for(int j=0;j<40;j++){
 float time=anim.Duration*j/40f;
 foreach(string bone in new[]{"Bone_Root","YF_Paddle_00"})
 f.WriteLine(string.Join(" ",anim.SampleBone(model,bone,time)));
 }}
}catch(Exception e){Console.WriteLine(e);Environment.Exit(1);}}}
