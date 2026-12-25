#!/usr/bin/env python3
"""Shader recipes for every program of the game: gen.py <gxp dir> <usse_dis> <classes> <recorded recipes.txt> <out>
classes: "hash cls N address v|f ..." a line. Pairs a fragment program with each vertex program whose outputs cover what
it reads, in the states play recorded. The recorded lines are kept as they are."""
import sys, re, subprocess, struct, collections, os
gdir, dis, clsf, rec, out = sys.argv[1:6]
M = (1 << 64) - 1
def step(h, w):  # HASH_STEP (gfx_gpu.c)
    raise NotImplementedError
src = open('runtime/gfx/gfx_gpu.c').read()
m = re.search(r'#define HASH_STEP\(h, w\)(.*)', src); print('macro:', m.group(1).strip())
K = re.search(r'\* (0x[0-9A-Fa-f]+)ull', m.group(1)); 
def step(h, w):
    h = ((h ^ w) * int(K.group(1), 16)) & M
    r = int(re.search(r'>> (\d+)', m.group(1)).group(1)) if '>>' in m.group(1) else 0
    if r: h ^= h >> r
    return h
def hb(b):
    n = len(b); C = [0x243F6A8885A308D3 ^ n, 0x13198A2E03707344, 0xA4093822299F31D0, 0x082EFA98EC4E6C89, 0x452821E638D01377, 0xBE5466CF34E90C6C, 0xC0AC29B7C97C50DD, 0x3F84D5B5B5470917]
    i = 0
    while i + 64 <= n:
        for k, w in enumerate(struct.unpack_from('<8Q', b, i)): C[k] = step(C[k], w)
        i += 64
    while i + 8 <= n: C[0] = step(C[0], struct.unpack_from('<Q', b, i)[0]); i += 8
    while i < n: C[1] = step(C[1], b[i]); i += 1
    h = C[0]
    for k in range(1, 8): h = step(h, C[k])
    return h
S = {}; P = []
for l in open(rec):
    if l[0] == 'S':
        w = l.split(None, 2); t = w[2].rstrip('\n'); assert hb(t.encode()) == int(w[1], 16), l; S[w[1]] = t
    elif l[0] == 'P': w = l.split(); P.append((w[1], w[2], tuple(w[3:])))
print('ids ok', len(S))
prog = {}
for l in open(clsf):
    w = l.split(); h, c, a, k = w[0], int(w[2]), w[3], w[4]
    b = open(f'{gdir}/{a}.gxp', 'rb').read(); fl = struct.unpack_from('<I', b, 0x14)[0]
    t = subprocess.run([dis, f'{gdir}/{a}.gxp'], capture_output=True, text=True).stdout
    if k == 'v':
        o = re.search(r'outputs:(.*)', t); outs = {}
        for n, x in re.findall(r'(color\d|texcoord\d|fog)\s+o\d+(?: x(\d))?', o.group(1) if o else ''): outs[n] = int(x or 4)
        attrs = tuple(re.findall(r'cat 0 type (\d+) comps (\d+).*?resource (\d+)', t)); prog[h] = dict(k=k, o=outs, attrs=attrs, t=t)
    else:
        need = set()
        for l2 in t.split('iterators')[1].splitlines()[1:] if 'iterators' in t else []:
            m2 = re.search(r'coord src (\d+)', l2)
            if m2: need.add('texcoord' + m2.group(1))
            m2 = re.search(r'(texcoord\d|color\d|fog)', l2)
            if m2: need.add(m2.group(1))
        prog[h] = dict(k=k, c=c, fl=fl, need=need, t=t)
nv = {h for h in prog if prog[h]['k'] == 'v'}; nf = set(prog) - nv
print(len(nv), 'vertex', len(nf), 'fragment')
vplan = {}; 
for i, t in S.items():
    w = t.split()
    if w[0] == 'v': vplan[w[1]] = (i, w[-1])
# a vertex program play never used: the plan of one with the same attributes
by = collections.defaultdict(set)
for h, (i, p) in vplan.items():
    if h in prog: by[prog[h]['attrs']].add(p)
ambig = [a for a, p in by.items() if len(p) > 1]; print('attribute lists', len(by), 'ambiguous', len(ambig))
new = {}
for h in sorted(nv - set(vplan)):
    p = by.get(prog[h]['attrs'], set())
    for q in p:
        t = f'v {h} 00000000 -1 00000000 00000000 0 0 - {q}'; new[f'{hb(t.encode()):016x}'] = t; vplan.setdefault(h, (f'{hb(t.encode()):016x}', q))
    if not p: print('no plan for', h, prog[h]['attrs'])
fid = {}
known = {}
for i, t in S.items():
    w = t.split()
    if w[0] == 'f' and int(w[3]) & 1024: known.setdefault(w[1], []).append((i, int(w[3]), int(w[7])))
bad = 0
for h in sorted(nf):
    kind = 1024 | (256 if prog[h]['fl'] & 0x40 else 0); 
    for i, k, z in known.get(h, []):
        if (k, z) != (kind, prog[h]['c']): bad += 1; print('differs', h, (k, z), (kind, prog[h]['c']))
    t = f'f {h} 00000000 {kind} 00000000 00000000 0 {prog[h]["c"]} - -'; i = f'{hb(t.encode()):016x}'
    fid[h] = i
    if i not in S: new[i] = t
print('fragment recipes that differ from play', bad)
st = collections.Counter(s for _, _, s in P); main = st.most_common(1)[0][0]
seen = set(P); add = []
hv = {i: t.split()[1] for i, t in list(S.items()) + list(new.items())}
viol = 0; exact = 0
for a, b, s in P:
    if hv[a] in prog and hv[b] in prog:
        o, n = set(prog[hv[a]]['o']), prog[hv[b]]['need']; viol += not n <= o; exact += n == o
print('recorded pairs', len(P), 'not covered', viol, 'exact', exact)
sizes = collections.Counter()
for v, (vi, _) in vplan.items():
    if v not in prog: continue
    for f in nf:
        if prog[f]['need'] <= set(prog[v]['o']):
            e = prog[f]['need'] == set(prog[v]['o']); sizes[e] += 1
            if e and (vi, fid[f], main) not in seen: add.append((vi, fid[f], main))
print('pairs exact/looser', dict(sizes), 'new', len(add))
print(collections.Counter(tuple(sorted(prog[f]['need'])) for f in nf)); print(collections.Counter(tuple(sorted(prog[v]['o'])) for v in nv))
with open(out, 'w') as o:
    o.write('# ativ shader recipes 1\n')
    for i, t in S.items():
        if t[0] == 'v' or int(t.split()[3]) & 1024: o.write(f'S {i} {t}\n')
    ok = {i for i, t in S.items() if t[0] == 'v' or int(t.split()[3]) & 1024}
    for i, t in new.items(): o.write(f'S {i} {t}\n')
    for a, b, s in P:
        if b in ok: o.write('P ' + ' '.join((a, b) + s) + '\n')
    for a, b, s in add: o.write('P ' + ' '.join((a, b) + s) + '\n')
