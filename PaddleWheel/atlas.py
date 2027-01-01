"""Pack BC3 blocks without recompressing any ship or team-colour pixels."""
from pathlib import Path
import struct
h=next(Path('../Emperor Song Dynasty - Yue Fei/Art/Units/Models/PWS').glob('*diff*.dds')).read_bytes()
w=Path('work/bc/YF_Oak.dds').read_bytes()
assert h[84:88]==w[84:88]==b'DXT5'
a=bytearray(h[:128])
struct.pack_into('<II',a,16,2048,2097152)
struct.pack_into('<I',a,28,12)
i=j=128
for level in range(12):
 width=max(1,512>>level)
 n=max(1,256>>level)
 k=max(1,128>>level)
 for row in range(n):
  left=h[i+row*n*16:i+(row+1)*n*16]
  right=w[j+row%k*k*16:j+(row%k+1)*k*16]*2
  a.extend((left+right)[:width*16])
 if level<10:i+=16*n*n
 if level<9:j+=16*k*k
assert len(a)==128+16*sum(max(1,512>>l)*max(1,256>>l) for l in range(12))
Path('work/YF_PaddleTeak.dds').write_bytes(a)
