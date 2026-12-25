"""font_ttf.py <font02.tfn.ckd> <raymanfontwitharabic.png> <out.ttf>: the game's bitmap menu font as a TrueType one.
Each glyph's alpha is traced at half coverage (marching squares, sub-pixel), so the launcher's page and the in-game overlay
write with the game's own letters at any size. Made from the player's copy: the result is theirs, never shared."""
import struct, sys
import numpy as np
from PIL import Image
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

def records(d):
    out = {}; o = 0xe0
    while o + 40 <= len(d):
        v = struct.unpack_from('>10i', d, o)
        if v[9] != 15 or not 0 < v[0] < 0xffff: break
        out[v[0]] = v[1:8]; o += 44
    return out

def contours(a, lv):
    """closed polygons of a >= lv, marching squares with linear interpolation"""
    a = np.pad(a, 1); H, W = a.shape; seg = {}
    b = a >= lv
    def e(x0, y0, x1, y1):
        p, q = a[y0, x0], a[y1, x1]; t = (lv - p) / (q - p); return (round(x0 + (x1 - x0) * t - 1, 4), round(y0 + (y1 - y0) * t - 1, 4))
    c = b[:-1, :-1] * 1 + b[:-1, 1:] * 2 + b[1:, 1:] * 4 + b[1:, :-1] * 8
    for y, x in zip(*np.nonzero((c > 0) & (c < 15))):
        k = c[y, x]
        T = lambda: e(x, y, x + 1, y); R = lambda: e(x + 1, y, x + 1, y + 1); B = lambda: e(x, y + 1, x + 1, y + 1); L = lambda: e(x, y, x, y + 1)
        for s, t in {1: [(L, T)], 2: [(T, R)], 3: [(L, R)], 4: [(R, B)], 5: [(L, T), (R, B)], 6: [(T, B)], 7: [(L, B)], 8: [(B, L)], 9: [(B, T)],
                     10: [(T, R), (B, L)], 11: [(B, R)], 12: [(R, L)], 13: [(R, T)], 14: [(T, L)]}[k]:
            p, q = s(), t()
            if p != q: seg.setdefault(p, []).append(q)
    out = []
    while seg:
        p0 = next(iter(seg)); p = p0; poly = []
        while p in seg:
            poly.append(p); n = seg[p].pop(); 
            if not seg[p]: del seg[p]
            p = n
            if p == p0: break
        if len(poly) > 3: out.append(poly)
    return out

def simplify(P, eps):
    P = np.array(P)
    def dp(i, j):
        if j <= i + 1: return []
        a, b = P[i], P[j % len(P)]; d = b - a; n = np.hypot(*d) or 1; q = P[i + 1:j] - a
        h = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / n if np.hypot(*d) > 1e-6 else np.hypot(q[:, 0], q[:, 1])
        k = int(h.argmax())
        if h[k] < eps: return []
        k += i + 1; return dp(i, k) + [k] + dp(k, j)
    m = int(np.hypot(*(P - P[0]).T).argmax())
    return P[[0] + dp(0, m) + [m] + dp(m, len(P))]

def main(tfn, png, out):
    sys.setrecursionlimit(9999)
    R = records(open(tfn, 'rb').read()); im = Image.open(png).convert('RGBA').getchannel('A')
    dw, dh = 1024, 2560; fx, fy = im.width / dw, im.height / dh; K = 10; base = 92; line = 113
    gl = ['.notdef']; cmap = {}; pens = {'.notdef': TTGlyphPen(None).glyph()}; adv = {'.notdef': (400, 0)}
    for c, (x, y, w, h, xo, yo, xa) in sorted(R.items()):
        n = 'uni%04X' % c; pen = TTGlyphPen(None)
        if w > 0 and h > 0 and c != 32 and c != 160:
            U = 1.5   # samples per unit of the font's own size
            box = (max(0, x * fx - .5), max(0, y * fy - .5), min(im.width, (x + w) * fx + .5), min(im.height, (y + h) * fy + .5))
            big = im.resize((int((w + 1 / fx) * U), int((h + 1 / fy) * U)), Image.BICUBIC, box=box)
            a = np.asarray(big, float)
            for poly in contours(a, 128):
                q = simplify(poly, .32)
                if len(q) < 3: continue
                pts = [(round((xo + (px + .5) / U - .5 / fx) * K), round((base - yo - (py + .5) / U + .5 / fy) * K)) for px, py in q]
                pen.moveTo(pts[0]); [pen.lineTo(p) for p in pts[1:]]; pen.closePath()
        g = pen.glyph(); gl.append(n); pens[n] = g; cmap[c] = n; adv[n] = (max(0, xa) * K, 0)
    # characters the game's font lacks, from ones it has
    for miss, has in ((0xa0, 32), (0x2019, 0x27), (0x2018, 0x27), (0x2013, 0x2d), (0x2014, 0x2d)):
        if miss not in cmap and has in cmap: cmap[miss] = cmap[has]
    fb = FontBuilder(960, isTTF=True); fb.setupGlyphOrder(gl); fb.setupCharacterMap(cmap); fb.setupGlyf(pens)
    for n in gl: g = fb.font['glyf'][n]; adv[n] = (adv[n][0], getattr(g, 'xMin', 0) or 0)
    fb.setupHorizontalMetrics(adv); fb.setupHorizontalHeader(ascent=base * K, descent=-(line - base) * K)
    fb.setupNameTable({'familyName': 'Legends Menu', 'styleName': 'Regular'}); fb.setupOS2(sTypoAscender=base * K, sTypoDescender=-(line - base) * K, usWinAscent=base * K, usWinDescent=(line - base) * K)
    fb.setupPost(); fb.save(out); print(len(gl), 'glyphs', ''.join(chr(c) for c in sorted(cmap) if c < 0x180))
main(*sys.argv[1:])
