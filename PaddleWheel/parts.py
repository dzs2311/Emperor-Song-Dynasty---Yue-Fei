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
from math import pi,cos,sin,hypot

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
skip=sorted(i for g in parts+shafts for i in g)
assert len(skip)==19055
with open('skip.txt','w') as f:
 for i in skip:print(i,file=f)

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
  beam(52.05*side,4,4.5,3.1,164,2.4)
  beam(41*side,4,6.5,3,164,3)
  for y in gaps:
   beam(40*side,y,5.9,27.8,1.85,2.25)
  for y in centres:
   beam(51.95*side,y,6.1,3.35,3.5,3.2)
   beam(51.95*side,y,7.85,3.55,3.3,.45,0)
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
      print(54.25*side+.75*d[0],(left+right)/2+d[1]*((right-left)/2-.06),3.3+d[2]*2.35,*n,*uv,file=f)
# Build the rotors in a right-handed axial, radial, tangential basis.
# Reuse slots from the discarded drums before allocating any new vertices.
slots=skip+list(range(len(v),65535))
rows=[l.split() for l in open('frame.txt')]
def quad(points,tile):
 a,b,c,d=points
 u=[b[i]-a[i] for i in range(3)]
 w=[c[i]-a[i] for i in range(3)]
 normal=[u[i-2]*w[i-1]-u[i-1]*w[i-2] for i in range(3)]
 length=hypot(*normal)
 assert length>1e-5
 for pt,(s,t) in zip(points,((.09,.09),(.91,.09),(.91,.91),(.09,.91))):
  ids.append(slots[len(rows)])
  rows.append((*pt,*(x/length for x in normal),(tile%4+s)/4,(tile//4+t)/4,2+axis))
def polar(x,r,a,t=0):
 return (x,y+r*cos(a)-t*sin(a),height+r*sin(a)+t*cos(a))
def hoop(x,width,inner,outer,tile,count):
 # Profile follows the outside, positive end, bore and negative end.
 profile=[(x-width/2,outer),(x+width/2,outer),(x+width/2,inner),(x-width/2,inner)]
 for j in range(count):
  a=phase+2*pi*j/count
  b=phase+2*pi*(j+1)/count
  for (s,r),(t,h) in zip(profile,profile[1:]+profile[:1]):
   quad([polar(s,r,a),polar(s,r,b),polar(t,h,b),polar(t,h,a)],tile)
def bar(x,r,a,width,span,thick,tile):
 for k in range(3):
  for sign in (-1,1):
   pts=[]
   for m,n in ((-1,-1),(1,-1),(1,1),(-1,1)):
    d=[0]*3
    d[k]=sign
    d[(k+1)%3]=sign*m
    d[(k+2)%3]=n
    pts.append(polar(x+d[0]*width/2,r+d[1]*span/2,a,d[2]*thick/2))
   quad(pts,tile)
height=6.25
with open('rig.txt','w') as f:
 for axis,y in enumerate(centres):
  phase=axis*pi/18
  ids=[]
  for side in (-1,1):
   for x in (44.65,48.35):
    hoop(side*x,.78,8.25,9.68,12,32)
   for j in range(6):
    bar(side*47.95,5.28,phase+j*pi/3,1.32,6.48,1.42,13)
   for j in range(12):
    bar(side*46.5,10.29,phase+j*pi/6,4.85,1.48,2.52,j)
   hoop(side*46.5,5.36,.82,2.62,14,16)
   hoop(side*49.23,.3,.84,2.28,14,16)
   hoop(side*42.1,22.6,.08,.94,14,12)
   hoop(side*53.65,1.38,.03,1.05,15,12)
  print(0,y,height,*ids,file=f)
 for x in (-46,46):print(x,-42,0,file=f)
assert len(skip)<len(rows)<len(slots)
with open('frame.txt','w') as f:
 for row in rows:print(*row,file=f)
