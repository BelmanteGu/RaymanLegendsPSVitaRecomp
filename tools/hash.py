import struct,itertools,re,os
M=0xffffffff
def mix(a,b,c):
    a=(a-b-c)&M;a^=c>>13; b=(b-c-a)&M;b^=(a<<8)&M; c=(c-a-b)&M;c^=b>>13
    a=(a-b-c)&M;a^=c>>12; b=(b-c-a)&M;b^=(a<<16)&M; c=(c-a-b)&M;c^=b>>5
    a=(a-b-c)&M;a^=c>>3; b=(b-c-a)&M;b^=(a<<10)&M; c=(c-a-b)&M;c^=b>>15
    return a,b,c
def h(s):
    k=s.upper().encode(); n=len(k); a=b=0x9E3779B9; c=0; i=0
    while n-i>=12:
        x,y,z=struct.unpack_from('<III',k,i); a,b,c=mix((a+x)&M,(b+y)&M,(c+z)&M); i+=12
    r=k[i:]+b'\0'*12; x,y=struct.unpack_from('<II',r); z=(r[8]<<8)|(r[9]<<16)|(r[10]<<24)
    return mix((a+x)&M,(b+y)&M,(c+n+z)&M)[2]
print('check %08x want 4660696d'%h('world/common/ui/common/components/uitextbox.tpl'), '%08x'%h('uitextbox.tpl'))
W={}
f=os.path.expanduser('~/.local/share/ProjectNativ/Nativ/library/decrypted/PCSE00277')
for r,_,fs in os.walk(f):
    for n in fs:
        p=os.path.join(r,n)
        if os.path.getsize(p)<60<<20 and (n.endswith(('.elf','.bin','.velf','.self'))):
            for m in re.findall(rb'[A-Za-z_][A-Za-z0-9_]{0,40}',open(p,'rb').read()):
                W[h(m.decode())]=m.decode()
dirs='UP DOWN LEFT RIGHT L R L1 R1 L2 R2 L3 R3 LT RT LB RB A B X Y CROSS CIRCLE SQUARE TRIANGLE START SELECT BACK X_LEFT Y_LEFT X_RIGHT Y_RIGHT LX LY RX RY LEFT_X LEFT_Y TRIGGER_LEFT TRIGGER_RIGHT TILT SHAKE'.split()
for p in ['','BUTTON_','PAD_','BTN_','PAD_BUTTON_','DPAD_','STICK_','JOY_','AXIS_','X360_','VITA_','TRIGGER_','THUMB_','SHOULDER_','BUMPER_']:
    for d in dirs:
        for s in ['','_X','_Y','_BUTTON']: W.setdefault(h(p+d+s),p+d+s)
def show(fn):
    d=open(S+fn,'rb').read(); w=[struct.unpack_from('>I',d,i)[0] for i in range(0,len(d)-3,2)]
    print('==',fn); i=0x1c+4; out=[]
    n=struct.unpack_from('>I',d,0x1c)[0]; o=0x20
    for _ in range(n):
        _,act,x,_,k=struct.unpack_from('>IIIII',d,o); o+=20; l=[]
        for _ in range(k):
            _,b,e=struct.unpack_from('>III',d,o); v=struct.unpack_from('>ff',d,o+12); o+=28; l.append((W.get(b,'%08x'%b),W.get(e,'%08x'%e),v if any(v) else ''))
        print(W.get(act,'%08x'%act),x or '',l)
S='/tmp/claude-1000/-home-belmante-Documentos-Projetos-Recomps-NOVOS-RaymanLegends-PSVitaRecomp/0970467b-91b9-4e94-81bb-02ed1ff94ddf/scratchpad/inp/'
for x in ['input_vita.isg.ckd','input_vita.isg.ckd8','input_menu_x360.isg.ckd','input_cheat_vita.isg.ckd']: show(x)
