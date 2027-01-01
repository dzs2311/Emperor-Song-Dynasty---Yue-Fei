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
slots=[i for i, in read('skip',int)]+list(range(47053,len(v)))
rows=read('frame')+read('foam')
assert len(slots)==len(rows)
used={i for face in faces for i in face}
assert max(used)<65536 and set(slots)<=used
for i,row in zip(slots,rows):
 uv=row[6:8]
 mapped=(.5+uv[0]*.25,.5*uv[1]) if len(row)==9 else (.5*uv[0],uv[1])
 assert dist(v[i]+n[i],row[:6]+mapped)<.0002
for j in range(0,len(slots),4):
 a,b,c,d=[v[i] for i in slots[j:j+4]]
 u=[b[i]-a[i] for i in range(3)]
 w=[c[i]-a[i] for i in range(3)]
 cross=[u[i-2]*w[i-1]-u[i-1]*w[i-2] for i in range(3)]
 assert sum(x*y for x,y in zip(cross,n[slots[j]]))>0
for k,(_,y,z,*ids) in enumerate(rig):
 for sign in (-1,1):
  points=[int(i) for i in ids if sign*v[int(i)][0]>0]
  tiles=Counter(int((n[i][3]-.5)*16)+4*int(n[i][4]*8) for i in points)
  assert all(tiles[t]==24 for t in range(12))
  assert tiles[12]==2*32*16 and tiles[13]==0
  for t in range(12):
   radii=[hypot(v[i][1]-y,v[i][2]-z) for i in points
          if int((n[i][3]-.5)*16)+4*int(n[i][4]*8)==t]
   assert 2.4<min(radii)<2.62 and 11<max(radii)<11.12
  assert tiles[14] and tiles[15]
  for i in points:
   a,b,c=v[i]
   r=hypot(b-y,c-z)
   assert r<11.12
   if r>1.1:assert 43.55<abs(a)<50.17
   assert min(abs(t-y) for j,t,*rest in rig if t!=y)/2-.925>r
print('12 closed guards, 24 rims, 144 long radial paddles; winding, UVs and swept clearance OK')
