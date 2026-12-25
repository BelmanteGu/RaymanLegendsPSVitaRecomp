"""ipkall.py idx | get <regex> <dir>: the whole index of Bundle_VITA.ipk"""
import struct,sys,re,zlib,os,lzma
p=os.path.expanduser('~/.local/share/ProjectNativ/Nativ/library/decrypted/PCSE00277/app0/data/Bundle_VITA.ipk')
f=open(p,'rb'); hd=f.read(64); base,n=struct.unpack_from('>II',hd,12); f.seek(0); H=f.read(base)
def parse(start):
    o=start; out=[]
    while o<base-40:
        c,size,z,t1,t2=struct.unpack_from('>IIIII',H,o)
        if not 1<=c<=4: break
        o+=20; offs=[struct.unpack_from('>Q',H,o+8*k)[0] for k in range(c)]; o+=8*c
        s=[]
        for _ in range(2):
            l,=struct.unpack_from('>I',H,o)
            if l>300: return out,o
            s.append(H[o+4:o+4+l].decode('latin1')); o+=4+l
        crc,fl=struct.unpack_from('>II',H,o); o+=8
        a,b=s; path=(b+a) if b.endswith('/') else (a+b); out.append((path,size,z,base+offs[0]))
    return out,o
if __name__=='__main__':
    best=([],0,0)
    for st in range(40,72):
        try: r,o=parse(st)
        except Exception as e: continue
        if len(r)>len(best[0]): best=(r,o,st)
    print('base',hex(base),'n',n,'got',len(best[0]),'end',hex(best[1]),'start',best[2],file=sys.stderr)
    if sys.argv[1]=='idx':
        for e in best[0]: print(e[0],e[1],e[2],hex(e[3]))
    else:
        for path,size,z,off in best[0]:
            if re.search(sys.argv[2],path):
                f.seek(off); d=f.read(z or size)
                if z: d=zlib.decompress(d)
                q=os.path.join(sys.argv[3],path.replace('cache/itf_cooked/vita/','')); os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(d); print(q[len(sys.argv[3]):],len(d))
