"""Local foam streaks. The fourth atlas row, second tile is unused by the long paddles."""
from random import Random
from math import sin,cos

rng=Random(2659)
rig=[list(map(float,line.split()[:3])) for line in open('rig.txt')][:-2]
tiger=len(rig)==2
assert len(rig) in (2,6)
rows=[]
for side in (-1,1):
 for station,(_,y,_) in enumerate(rig):
  for j in range(44 if tiger else 26):
   # Long broken crests at the guard, sparse shorter flecks further out.
   band=rng.random()**1.7
   x=side*((57.5 if tiger else 55.4)+band*(5.8 if tiger else 4.5))
   cy=y+rng.uniform(-12 if tiger else -8,18 if tiger else 12)+band*3
   z=-18+rng.uniform(-.6,.34)-band*.38
   span=rng.uniform(1.7,5.4)*(1-.47*band)*(1.23 if tiger else 1)
   width=rng.uniform(.38,1.15)*(1-.5*band)
   angle=side*rng.uniform(-.21,.36)
   idx=len(rig)+2+(4 if side>0 else 0)+(j+station)%4
   for dx,dy,u,v in [(-.5,-.14,.12,.3),(.05,-.54,.28,.1),(.5,.04,.8,.37),(-.12,.58,.5,.91)]:
    rows.append((x+dx*width+dy*span*sin(angle),cy+dy*span*cos(angle),z+dx*.14,0,0,1,
                 (1+u)/4,(3+v)/4,idx))
with open('foam.txt','w') as out:
 for row in rows:print(*row,file=out)
assert len(rows)%4==0
