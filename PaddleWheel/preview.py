from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
v=np.loadtxt('work/vertices.txt')
tri=np.loadtxt('work/faces.txt',dtype=int)
rig=[np.fromstring(l,sep=' ') for l in open('work/rig.txt')][:6]
motion=np.loadtxt('work/motion.txt').reshape(-1,2,4,4)
ids=np.zeros(len(v),int)
for i,r in enumerate(rig):ids[r[3:].astype(int)]=i+1
tri=tri[(v[tri,0].max(1)>0)&(v[tri,1].max(1)>-112)&(v[tri,1].min(1)<115)]
panel=np.isin(tri[:,0],np.loadtxt("work/cover.txt",dtype=int))
uv=np.loadtxt('work/normals.txt')[:,3:]
atlas=np.array(Image.open(next(Path('../Emperor Song Dynasty - Yue Fei/Art/Units/Models/PWS').glob('*diff*.dds'))).convert('RGB'))
paint=np.isin(tri[:,0],np.loadtxt('work/paint.txt')[:,0])
tx,ty=(uv[tri].mean(1)*1024).astype(int).T
colors=atlas[ty%1024,tx%1024]
frames=[]
for f in range(80):
 root,axis=motion[f//4]
 angle=np.arctan2(axis[1,2],axis[1,1])+np.pi/10*(f%4)/4
 axis=axis.copy()
 axis[1:3,1:3]=[[np.cos(angle),np.sin(angle)],[-np.sin(angle),np.cos(angle)]]
 p=v.copy()
 for i,r in enumerate(rig):
  mask=ids==i+1
  p[mask]=(v[mask]-r[:3])@axis[:3,:3]+r[:3]
 p[:,2]+=root[3,2]
 a,b,c=p[tri].transpose(1,0,2)
 n=np.cross(b-a,c-a)
 light=np.abs(n@np.array([.45,-.5,.74]))/(np.linalg.norm(n,axis=1)+1e-7)
 wood=np.where((ids[tri[:,0]]>0)[:,None],[218,145,74],[108,77,56])
 wood[tri[:,0]>=47053]=[138,95,54]
 outer=panel&(n[:,0]>0)
 wood[paint]=colors[paint]
 wood[panel]=[175,124,65]
 wood[outer]=[38,61,124]
 col=(wood*(.46+.66*light[:,None])+[12,12,14]).astype(int)
 x,y,z=p.T
 xy=np.stack([846+9.5*(y+.18*(x-48)),514-9.5*(.73*z-.68*(x-48)+.12*y)],1).astype(int)
 depth=(x-.18*y+.94*z)[tri].mean(1)
 im=Image.new('RGB',(1800,720),'#185060');d=ImageDraw.Draw(im)
 for j in range(250):
  u=(j*719+f*6)%1800;h=200+(j*89)%520
  d.line((u,h,u+12+j%50,h-(12+j%50)*.12),(39,105,119),2)
 depth[outer]+=25
 depth[paint]+=5
 for k in depth.argsort():
  if panel[k] and n[k]@np.array([1,-.18,.94])<=0:continue
  if max(a[k,2],b[k,2],c[k,2])<0:continue
  d.polygon(xy[tri[k]].flatten().tolist(),tuple(col[k]))
 for i in range(0,288,24):
  q=np.loadtxt('work/cover.txt',dtype=int)[i+4:i+8]
  if v[q[0],0]>0:
   d.line(xy[np.r_[q,q[0]]].flatten().tolist(),(205,158,87),3)
 frames.append(im.resize((900,360),Image.LANCZOS).quantize(colors=96,dither=Image.NONE))
 if f==0:frames[0].save('work/frame.png')
frames[0].save('WheelSlim.gif',save_all=True,append_images=frames[1:],duration=30,loop=0)
