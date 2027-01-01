"""Check both sides of the exported run, charge and stop tracks against water level."""
from pathlib import Path
for directory,axes in ((Path('work'),6),(Path('work/feihu'),2)):
 def read(name):
  return [tuple(map(float,line.split())) for line in (directory/(name+'.txt')).read_text().splitlines()]
 foam=read('foam')
 points=read('vertices')[-len(foam):]
 assert all(p[2]<-17 for p in points)
 assert {r[8] for r in foam}==set(range(axes+2,axes+10))
 for clip in (['Run','Charge','Stop'] if axes==6 else ['Run','Stop']):
  motion=read('spray_'+clip)
  assert len(motion)==40*8
  for frame in range(40):
   count=[0,0]
   for vertex,row in zip(points,foam):
    dx,dy,dz=motion[frame*8+int(row[8])-axes-2]
    x,y,z=vertex
    assert abs(dx)<=1.21 and abs(dy)<=7.01 and z+18+dz<2.2
    if z+18+dz>0:count[int(x>0)]+=1
   if clip!='Stop':assert min(count)>0
   elif frame>=16:assert sum(count)==0
  print(directory,clip,'40 samples OK')
