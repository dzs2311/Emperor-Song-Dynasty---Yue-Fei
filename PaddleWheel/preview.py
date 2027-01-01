"""Local orthographic preview with depth testing and the exported hull / wheel UVs."""
from pathlib import Path
import numpy as np
from numba import njit
from PIL import Image
import sys
tiger='--feihu' in sys.argv
work='work/feihu/' if tiger else 'work/'
v=np.loadtxt(work+'vertices.txt')
faces=np.loadtxt(work+'faces.txt',dtype=np.int32)
uv=np.loadtxt(work+'normals.txt')[:,3:].copy()


motion=np.loadtxt(work+'motion.txt').reshape(-1,2,4,4)
rig=[np.fromstring(l,sep=' ') for l in open(work+'rig.txt')][:2 if tiger else 6]
foam=np.loadtxt(work+'foam.txt')
bands=foam[:,8].astype(int)-len(rig)-2
spray=np.loadtxt(work+'spray_Run.txt').reshape(40,8,3)
ids=np.zeros(len(v),np.int32)
for i,r in enumerate(rig):ids[r[3:].astype(int)]=i+1
faces=faces[v[faces,0].max(1)>10]
ship=np.array(Image.open('Release/YF_PaddleTeak.dds').convert('RGBA'))
wood=ship
@njit
def draw(q,faces,uv,ids,ship,wood,lights,z):
 h,w=600,1800
 img=np.empty((h,w,3),np.uint8)
 depth=np.full((h,w),-1e5)
 for j in range(h):
  for i in range(w):
   ripple=3*np.sin(.042*i+.17*j)+2*np.sin(j*.45-i*.01)
   img[j,i,0]=36+ripple
   img[j,i,1]=91+ripple
   img[j,i,2]=95+ripple
 for f in range(len(faces)):
  a,b,c=faces[f]
  x,y,d=q[a]
  bx,by,bd=q[b]
  cx,cy,cd=q[c]
  det=(bx-x)*(cy-y)-(by-y)*(cx-x)
  if det>=-.00001:continue
  atlas=wood if ids[a] else ship
  size=len(atlas)
  for j in range(max(0,int(min(y,by,cy))),min(h,int(max(y,by,cy))+1)):
   for i in range(max(0,int(min(x,bx,cx))),min(w,int(max(x,bx,cx))+1)):
    t=((i-x)*(cy-y)-(j-y)*(cx-x))/det
    s=((bx-x)*(j-y)-(by-y)*(i-x))/det
    r=1-t-s
    if min(t,s,r)<0:continue
    k=d*r+bd*t+cd*s
    if k<=depth[j,i] or z[a]*r+z[b]*t+z[c]*s<0:continue
    depth[j,i]=k
    u=int(size*(uv[a,0]*r+uv[b,0]*t+uv[c,0]*s)*2)%(2*size)
    l=int(size*(uv[a,1]*r+uv[b,1]*t+uv[c,1]*s))%size
    alpha=atlas[l,u,3]/255.
    for m in range(3):
     val=atlas[l,u,m]*alpha+(1-alpha)*(36,59,134)[m]
     img[j,i,m]=min(255,lights[f]*val+6)
 return img
def render(f,scale):
 root,axis=motion[f//4]
 rot=axis[:3,:3]@root[:3,:3].T
 p=v.copy()
 for i,r in enumerate(rig):
  mask=ids==i+1
  p[mask]=(v[mask]-r[:3])@rot+r[:3]
 if tiger:
  p[:,1]+=.584412
  p=p@root[:3,:3]+root[3,:3]
 else:
  p[:,2]+=motion[0,0,3,2]
 p[-len(foam):]=v[-len(foam):]+spray[f//4,bands]+[0,0,18]
 a,b,c=p[faces].transpose(1,0,2)
 n=np.cross(b-a,c-a)
 light=(n@np.array([.41,-.42,.8]))/(np.linalg.norm(n,axis=1)+1e-8)
 x,y,z=p.T
 y=y+32.85 if tiger else y-4
 q=np.stack([900+scale*(y+.13*(x-47)),258+scale*(.76*(x-47-.13*y)-.65*(z-9)),x-.13*y+1.17*z],1)
 im=draw(q,faces,uv,ids,ship,wood,.75+.43*np.maximum(0,light),z)
 return Image.fromarray(im).resize((900,300),Image.LANCZOS)
render(0,14 if tiger else 10).save('FeihuSide.png' if tiger else 'OakSide.png')
frames=[]
for f in range(0,160,4):
 im=render(f,14 if tiger else 13)
 if f==8:im.save(work+'foam.png')
 if not f:palette=im.quantize(colors=192,dither=Image.NONE)
 frames.append(im.quantize(palette=palette,dither=Image.NONE))
frames[0].save('FeihuFoam.gif' if tiger else 'WheelFoam.gif',save_all=True,append_images=frames[1:],duration=([20,30]*20 if tiger else [30,30,40]*13+[30]),loop=0)
