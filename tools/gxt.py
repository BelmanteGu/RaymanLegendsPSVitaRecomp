"""gxt.py <in dir> <out dir>: the bundle's .tga/.png.ckd textures (a TEX header, then a Vita GXT) as PNG"""
import struct,sys,os,io
import numpy as np
from PIL import Image
def decode(d):
    h=struct.unpack_from('>I',d,0x28)[0]; g=d.index(b'GXT\0'); off=struct.unpack_from('<I',d,g+0x20)[0]
    typ,fmt,w,hh=struct.unpack_from('<IIHH',d,g+0x30); data=d[g+off:]
    k=fmt>>24
    if k not in (0x85,0x86,0x87): return None,(hex(typ),hex(fmt),w,hh)
    bs=8 if k==0x85 else 16; bw,bh=(w+3)//4,(hh+3)//4
    b=np.frombuffer(data,np.uint8,bw*bh*bs).reshape(-1,bs) if typ!=0 else None
    if typ==0:
        pw=1<<(bw-1).bit_length() if bw>1 else 1; ph=1<<(bh-1).bit_length() if bh>1 else 1
        X,Y=np.meshgrid(np.arange(bw),np.arange(bh)); m=min(pw,ph).bit_length()-1; idx=np.zeros_like(X)
        for i in range(m): idx|=((Y>>i)&1)<<(2*i); idx|=((X>>i)&1)<<(2*i+1)
        idx|=((X>>m) if pw>ph else (Y>>m))<<(2*m)
        a=np.frombuffer(data,np.uint8,pw*ph*bs).reshape(-1,bs); b=a[idx.ravel()]
    four={0x85:b'DXT1',0x86:b'DXT3',0x87:b'DXT5'}[k]
    hdr=b'DDS '+struct.pack('<7I44x',124,0x1007,hh,w,0,0,0)+struct.pack('<2I4s5I',32,4,four,0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)
    im=Image.open(io.BytesIO(hdr+b.tobytes())); im.load(); return im.convert('RGBA'),(four.decode(),w,hh)
if __name__=='__main__':
    for r,_,fs in os.walk(sys.argv[1]):
        for n in fs:
            if n.endswith(('.tga.ckd','.png.ckd')):
                p=os.path.join(r,n)
                try: im,i=decode(open(p,'rb').read())
                except Exception as e: print('ERR',n,e); continue
                tw,th=struct.unpack_from('>HH',open(p,'rb').read(),0x10)
                if im is None: print('??',n,i); continue
                o=os.path.join(sys.argv[2],n[:-8]+'.png'); im.save(o)
                print(n[:-8],i,'decl',tw,th)
