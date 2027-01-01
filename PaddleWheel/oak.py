"""Generate a mipmapped BGRA8 atlas; each of the twelve paddles owns a grain tile."""
import math,random,struct
from pathlib import Path
rng=random.Random(417)
colors=[(180,140,95),(121,85,54)]*6+[(151,47,32),(202,161,111),(56,51,47),(207,141,68)]
def noise(i,j,seed):
 a=(i*73856093)^(j*19349663)^(seed*83492791)
 return ((a*a*15731+a*789221+1376312589)&65535)/32768-1
def field(x,y,seed):
 i,j=math.floor(x),math.floor(y)
 a,b=x-i,y-j
 a,b=a*a*(3-2*a),b*b*(3-2*b)
 return ((1-a)*noise(i,j,seed)+a*noise(i+1,j,seed))*(1-b)+((1-a)*noise(i,j+1,seed)+a*noise(i+1,j+1,seed))*b
def smooth(x):
 x=max(0,min(1,x))
 return x*x*(3-2*x)
pixels=bytearray()
for y in range(512):
 for x in range(512):
  tile=(y//128)*4+x//128
  u,v=(x%128)/127,(y%128)/127
  phase=tile*13.77
  t=v+.017*math.sin(6*u+phase+v*4)+.006*math.sin(11*u+phase)
  grain=6*math.sin(32*t+phase)+5*math.cos(137*t+phase)+3*math.cos(411*t+u)
  # The longest dimension follows the grain, with end checks and a wet outer tip.
  patch=field(u*6,v*8,tile+4)
  fiber=field(u*5,t*49,tile+26)
  grain+=14*fiber+11*patch+5*field(u*12,t*83,tile+30)
  wear=0
  if tile==13:
   rgb=[c+22*patch+10*fiber for c in (158,197,202)]
  elif tile<12:
   wet=smooth((u-.64+.06*patch+.024*fiber)/.24)
   bleach=.17+.32*smooth(patch+.43)
   edge=min(abs(v-.1),abs(v-.9),abs(u-.9))
   wear=(37+17*fiber)*math.exp(-edge*42)
   for j in range(4):
    start=.62+.18*math.sin(phase+j*5)
    dist=abs(t-(.21+j*.19+.048*math.sin(j*8+phase)+.015*patch))
    wear-=53*math.exp(-dist*132)*smooth((u-start)/.09)
   # Localised grey oxidised fibres; preserve the dark/light sequence.
   rgb=[(c*(1-bleach)+grey*bleach)*(1-.245*wet)+grain+wear
        for c,grey in zip(colors[tile],[(160,150,131),(117,106,91)][tile%2])]
  else:
   if tile==12:
    scuff=smooth((.053-abs(min(v,1-v)-.09)+.023*fiber)*16)
    rgb=[c+grain*.55+scuff*(raw-c) for c,raw in zip(colors[tile],(194,132,81))]
   else:
    rgb=[c+grain*(.85 if tile==13 else .38) for c in colors[tile]]
  delta=rng.gauss(0,4)+4*math.sin(phase)
  pixels.extend([max(0,min(255,int(c+delta))) for c in reversed(rgb)]+[255])
with Path('work/YF_Oak.dds').open('wb') as f:
 f.write(b'DDS '+struct.pack('<31I',124,0x2100f,512,512,2048,0,10,*([0]*11),
   32,65,0,32,0xff0000,0xff00,255,0xff000000,0x401008,0,0,0,0))
 n=512
 while n:
  f.write(pixels)
  pixels=bytearray((pixels[i]+pixels[i+4]+pixels[i+4*n]+pixels[i+4*n+4]+2)//4
   for y in range(0,n-1,2) for x in range(0,n-1,2) for i in range(4*(y*n+x),4*(y*n+x)+4))
  n//=2
