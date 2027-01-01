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
parts=[g for g in groups.values() if len(g) in (19,20,78,104,112) and abs(bounds(g)[0])>42 and bounds(g)[4]<9]
hubs=sorted([sum(v[i][1] for i in g)/len(g) for g in parts if len(g)==78 and v[g[0]][0]>0])
assert len(hubs)==12
from math import atan2,pi,cos,sin,hypot
skip=[]
paint=[]
out=list(v)
shafts=[g for g in groups.values() if len(g)==44 and max(abs(x) for x in bounds(g)[:2])>45 and bounds(g)[4]<4]
assert len(shafts)==24
# Reuse the 288 vertices of the six old cover meshes as twelve closed side panels.
cover=sorted(i for g in groups.values() if len(g) in (12,56,76)
             and max(abs(x) for x in bounds(g)[:2])>48 and bounds(g)[4]<5 for i in g)
assert len(cover)==288
with open('cover.txt','w') as f:
 for i in cover:print(i,file=f)
drums=[]
for y in hubs:
 pieces=[g for g in parts if abs(sum(v[i][1] for i in g)/len(g)-y)<6]
 assert Counter(20 if len(g)==19 else len(g) for g in pieces)=={20:24,78:2,104:4,112:4}
 ring=[v[i] for g in pieces if len(g)==112 for i in g]
 cy,cz=[(min(a)+max(a))/2 for a in list(zip(*ring))[1:]]
 rods=[g for g in shafts if abs(sum(v[i][1] for i in g)/len(g)-cy)<1]
 assert len(rods)==2
 drums.append((cy,cz,pieces,rods))
with open('rig.txt','w') as f:
 for j in range(0,12,2):
  centre=(drums[j][0]+drums[j+1][0])/2
  ids=[]
  for k,(cy,cz,pieces,rods) in enumerate(drums[j:j+2]):
   for g in pieces+rods:
    blade=len(g) in (19,20)
    # Keep every blade of the first drum, discarding only the second drum.
    if k:
     skip.extend(g)
     continue
    lo,hi=sorted(abs(x) for x in bounds(g)[:2])
    for i in g:
     x,y,z=v[i]
     sign=1 if x>0 else -1
     if len(g)==44:
      start,end=min(lo,31),53.35
      radius=start+(end-start)*(abs(x)-lo)/(hi-lo)
     else:
      radius=44.15+(abs(x-.085)-42.78)*1.52
     # Rotate each rigid wheel in bind space, keeping its axle fixed.
     dy,dz=y-cy,z-cz
     phase=(j//2)*pi/18
     out[i]=(sign*radius,centre+1.75*(dy*cos(phase)-dz*sin(phase)),5.1+1.75*(dy*sin(phase)+dz*cos(phase)))
     if blade:
      angle=atan2(sum(v[h][2]-cz for h in g),sum(v[h][1]-cy for h in g))
      tile=round(angle*6/pi)%12
      u=.10+.8*(hypot(dy,dz)-.65)/5.05
      w=.10+.8*(abs(x)-lo)/(hi-lo)
     else:
      tile={112:12,104:15,78:13,44:14}[len(g)]
      u,w=.5+dy*.077,.5+dz*.077
     paint.append((i,(tile%4+u)/4,(tile//4+w)/4,phase,1.52 if len(g)!=44 else (end-start)/(hi-lo)))
     ids.append(i)
  print(0,centre,5.1,*ids,file=f)
 for x in (-46,46):print(x,-42,0,file=f)
with open('skip.txt','w') as f:
 for i in skip:print(i,file=f)
with open('paint.txt','w') as f:
 for row in paint:print(*row,file=f)
with open('shape.txt','w') as f:
 for i,xyz in enumerate(out):
  if v[i]!=xyz:print(i,*xyz,file=f)

# Stationary outer rail, through-beams between blade envelopes and paired bearings.
centres=[(drums[j][0]+drums[j+1][0])/2 for j in range(0,12,2)]
gaps=[centres[0]-13.4]+[(a+b)/2 for a,b in zip(centres,centres[1:])]+[centres[-1]+13.4]
assert min(abs(y-c) for y in gaps for c in centres)>10+1.5
with open('frame.txt','w') as f:
 def beam(x,y,z,w,l,h,trim=0):
  for axis in range(3):
   for sign in (-1,1):
    for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
     d=[0]*3
     d[axis]=sign
     d[(axis+1)%3]=a*sign
     d[(axis+2)%3]=b
     n=[0]*3
     n[axis]=sign
     uv=((95+a*80)/384,(201+b*5)/384) if trim else ((86+75*a)/384,(248+29*b)/384)
     print(x+d[0]*w/2,y+d[1]*l/2,z+d[2]*h/2,*n,*uv,file=f)
 for side in (-1,1):
  beam(52.05*side,4,5.15,3.1,164,3.1)
  beam(41*side,4,6.5,3,164,3)
  for y in gaps:
   beam(40*side,y,5.9,27.8,1.85,2.25)
  for y in centres:
   beam(51.95*side,y,5.1,3.35,4.5,4.4)
   beam(51.95*side,y,7.36,3.55,3.8,.56,1)
   beam(42*side,y,5.1,3.1,4.5,5)

# Split normals at every edge. Both sides use outward CCW winding.
# Reuse original team-colour and gold border UV rectangle on the exterior.
with open('panels.txt','w') as f:
 for side in (-1,1):
  for left,right in zip(gaps,gaps[1:]):
   for axis in range(3):
    for sign in (-1,1):
     for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
      d=[0]*3
      d[axis]=sign
      d[(axis+1)%3]=a*sign
      d[(axis+2)%3]=b
      n=[0]*3
      n[axis]=sign
      if axis==0 and sign==side:
       uv=(.7551746 if a>0 else .9947045,.0118342 if b>0 else .1036982)
      elif axis==2 and sign==1:
       uv=((95+b*80)/384,(201+a*5)/384)
      else:
       uv=((86+75*a)/384,(248+29*b)/384)
      print(54.25*side+.75*d[0],(left+right)/2+d[1]*((right-left)/2-.06),5.25+d[2]*3.8,*n,*uv,file=f)
