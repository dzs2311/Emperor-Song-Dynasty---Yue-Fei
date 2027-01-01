from collections import Counter
from math import dist,hypot
from pathlib import Path
def read(name,kind=float):
 return [tuple(map(kind,line.split())) for line in Path(name+'.txt').read_text().splitlines()]
v=read('vertices')
n=read('normals')
faces=read('faces',int)
cover=[a for a, in read('cover',int)]
panels=read('panels')
idx=set(cover)
assert len(idx)==288
for i,p in zip(cover,panels):
 assert dist(v[i]+n[i],p[:6]+(p[6]*.5,p[7]))<.0001
for k in range(0,288,24):
 ids=set(cover[k:k+24])
 edges=Counter()
 pts={v[i] for i in ids}
 assert len(pts)==8
 for face in faces:
  if ids.isdisjoint(face):continue
  assert ids.issuperset(face)
  a,b,c=[v[i] for i in face]
  for i in range(3):
   edges[(v[face[i]],v[face[(i+1)%3]])]+=1
  u=[b[i]-a[i] for i in range(3)]
  w=[c[i]-a[i] for i in range(3)]
  cross=[u[i-2]*w[i-1]-u[i-1]*w[i-2] for i in range(3)]
  for j in face:
   assert sum(x*y for x,y in zip(cross,n[j]))>0
   assert sum((a[t]-sum(p[t] for p in pts)/8)*n[j][t] for t in range(3))>0
 assert len(edges)==36 and all(edges[b,a]==count==1 for (a,b),count in edges.items())
rig=read('rig')[:6]
for _,y,z,*ids in rig:
 wheel=[v[int(i)] for i in ids]
 assert max(abs(x) for x,_,_ in wheel)<53.5
 assert max(hypot(b-y,c-z) for a,b,c in wheel)<10
 assert all(44.0<abs(a)<49.1 for a,b,c in wheel if hypot(b-y,c-z)>2)
print('12 closed panels, 144 outward triangles, 288 normals and UVs, axle clearance OK')

skip={i for i, in read('skip',int)}
used={j for t in faces for j in t}
assert not skip.intersection(used)
paint=read('paint')
for i,u,w,phase,scale in paint:
 assert int(i) in used and dist(n[int(i)][3:],(.5+.25*u,.5*w))<1e-5
assert len([i for i,u,w,_,_ in paint if u<.25 and w>.75])==12*2*112
print(len(paint),'painted vertices verified')
# Verify all 12 blade directions on each side from the saved mesh and its blade UV band.
from math import atan2, pi
blades={int(i):int(u*4)+4*int(w*4) for i,u,w,_,_ in paint if w<.75}
for k,(_,y,z,*ids) in enumerate(rig):
 for sign in (-1,1):
  sectors=set()
  for i in set(blades).intersection(map(int,ids)):
   if sign*v[i][0]<=0 or hypot(v[i][1]-y,v[i][2]-z)<9:continue
   sector=round((atan2(v[i][2]-z,v[i][1]-y)-k*pi/18)*6/pi)%12
   assert sector==blades[i]
   sectors.add(sector)
  assert len(sectors)==12
print('144 alternating blades verified')
