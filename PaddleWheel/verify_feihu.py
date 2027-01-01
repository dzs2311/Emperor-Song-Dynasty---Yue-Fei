from pathlib import Path
from collections import Counter
from math import dist,hypot
def read(name,cast=float):
 return [tuple(map(cast,line.split())) for line in Path(name+'.txt').read_text().splitlines()]
v=read('vertices')
n=read('normals')
rig=read('rig')[:2]
pool=[i for i, in read('skip',int)]
slots=pool+list(range(6766,len(v)))
rows=read('frame')+read('foam')
assert len(slots)==len(rows)
faces=read('faces',int)
assert set(slots)<=set(i for face in faces for i in face)
for i,row in zip(slots,rows):
 u,w=row[6:8]
 assert dist(v[i]+n[i],row[:6]+((.5+.25*u,.5*w) if len(row)==9 else (.5*u,w)))<.0002
for k in range(0,len(slots),4):
 a,b,c,d=[v[i] for i in slots[k:k+4]]
 u=[b[i]-a[i] for i in range(3)]
 w=[c[i]-a[i] for i in range(3)]
 assert sum((u[i-2]*w[i-1]-u[i-1]*w[i-2])*n[slots[k]][i] for i in range(3))>0
for _,y,z,*ids in rig:
 for sign in (-1,1):
  wheel=[int(i) for i in ids if sign*v[int(i)][0]>0]
  tiles=Counter(int((n[i][3]-.5)*16)+4*int(n[i][4]*8) for i in wheel)
  assert all(tiles[t]==24 for t in range(12)) and tiles[12]==1024
  for i in wheel:
   x,b,c=v[i]
   r=hypot(b-y,c-z)
   assert r<16.6<19.6-1.4
   if r>1.6:assert 39.6<abs(x)<51.7
# The first four original vertices are a separate legacy oar marker.
hull=set(range(4,6766))-set(pool)
assert max(abs(v[i][0]) for i in hull if v[i][2]<41)<40
samples=read('motion')[::2]
heights=[r[14]+side*45.8*r[2]+(y+.584412)*r[6]+z*r[10] for _,y,z,*_ in rig for r in samples for side in (-1,1)]
assert min(heights)>3.94 and max(heights)<16.56
print('Feihu: 4 wheels, 48 blades, clearances and UVs OK; running axis heights',min(heights),max(heights))
