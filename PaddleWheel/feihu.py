from collections import defaultdict,Counter
v=[tuple(map(float,l.split()[:3])) for l in open('pts')]
p=list(range(len(v)))
def find(i):
 while i!=p[i]:p[i]=p[p[i]];i=p[i]
 return i
seen={}
for i,x in enumerate(v):p[i]=find(seen.setdefault(x,i))
for l in open('tri'):
 a,b,c=map(int,l.split());p[find(b)]=find(a);p[find(c)]=find(a)
groups=defaultdict(list)
for i in range(len(v)):groups[find(i)].append(i)
def bounds(g):return [round(y,2) for xs in zip(*(v[i] for i in g)) for y in (min(xs),max(xs))]
# Keep both original longitudinal stations. Remove the paired hoods and static rotors.
from pathlib import Path
rings=[g for g in groups.values() if len(g)==112]
stations=sorted({round(sum(bounds(g)[2:4])/2,1) for g in rings})
assert len(stations)==2 and len(rings)==8
old=[g for g in groups.values() if len(g) in (112,104,78) or
     (len(g)==20 and min(abs(x) for x in bounds(g)[:2])>36 and bounds(g)[4]<35) or
     (len(g) in (40,44) and bounds(g)[4]<25)]
assert Counter(map(len,old))=={112:8,104:8,78:4,20:48,44:4,40:2}
pool=sorted(i for g in old for i in g)
Path('skip.txt').write_text(''.join(str(i)+'\n' for i in pool))
for file in ['cover','panels']:Path(file+'.txt').write_text('')
slots=pool+list(range(len(v),65535))
rows=[]
def beam(x,y,z,w,l,h,guard=False):
 for axis in range(3):
  for sign in (-1,1):
   for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
    d=[0]*3
    d[axis]=sign
    d[(axis+1)%3]=a*sign
    d[(axis+2)%3]=b
    n=[0]*3
    n[axis]=sign
    uv=((86+75*a)/384,(248+29*b)/384)
    if guard and axis==0 and sign*x>0:uv=(.875-.119*a,.058-.045*b)
    rows.append((x+d[0]*w/2,y+d[1]*l/2,z+d[2]*h/2,*n,*uv))
height=24.0
for side in (-1,1):
 for y in stations:
  for t in (-19.6,19.6):beam(39*side,y+t,height-1.6,34,2.8,3.6)
  beam(38*side,y,height,3.2,41,4.6)
  beam(53.6*side,y,height-1.7,3.4,42,3.8)
  beam(53.6*side,y,height,3.8,5.2,5.4)
  beam(56*side,y,height-5,2.0,42,7.5,True)
# Carry over the approved red rotor geometry, not the larger ship's hull or animation.
source=[list(map(float,l.split())) for l in open('../frame.txt')]
axes=[list(map(float,l.split()[:3])) for l in open('../rig.txt')]
with open('rig.txt','w') as f:
 for k,y in enumerate(stations):
  ids=[]
  for row in source:
   if len(row)!=9 or row[-1]!=2+k:continue
   x,b,c=row[:3]
   # Uniform scale keeps radial normals and blade proportions intact.
   xx=(1 if x>0 else -1)*(45.8+(abs(x)-46.5)*1.5)
   ids.append(slots[len(rows)])
   rows.append((xx,y+(b-axes[k][1])*1.5,height+(c-axes[k][2])*1.5,*row[3:]))
  assert len(ids)==4416
  print(0,y,height,*ids,file=f)
 for x in (-46,46):print(x,-64,15,file=f)
with open('frame.txt','w') as f:
 for row in rows:print(*row,file=f)
