"""launcher_assets.py <captures dir> <out dir>: the launcher's pictures, cut from frames of the game itself (the player's copy).
logo.png     the title logo alone on black (l3-*.ppm); panel corners from the network panel on black (pn-*.ppm)"""
import sys, glob, json
import numpy as np
from PIL import Image
C, O = sys.argv[1:3]
PLUM = np.array([85, 50, 74.])
def cut(a):   # on black: the plum's own coverage gives the edge's alpha
    a = a.astype(float); al = np.clip((a / PLUM).max(2), 0, 1); al[al < .06] = 0
    rgb = np.where(al[..., None] > 0, a / np.maximum(al[..., None], 1e-3), 0); return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).round().astype(np.uint8), 'RGBA')
f = sorted(glob.glob(C + '/l3-*.ppm'), key=lambda n: int(n.split('-')[-1][:-4]))[-1]
im = np.asarray(Image.open(f)).copy(); im[:, :420] = 0; im[640:] = 0
logo = cut(im); logo = logo.crop(logo.getbbox()); logo.save(O + '/logo.png'); print('logo', logo.size)
a = np.asarray(Image.open(sorted(glob.glob(C + '/pn-*.ppm'))[-1])).copy()
blue = (a[..., 2].astype(int) - a[..., 0] > 30) & (a[..., 2] > 95)
r = np.nonzero(blue[:, 500:1300].mean(1) > .6)[0]; y0, y1 = r[0], r[-1]; c = np.nonzero(blue[y0 + 20:y1 - 20].mean(0) > .6)[0]; x0, x1 = c[0], c[-1]
pl = lambda p: np.abs(p.astype(int) - PLUM).max(-1) < 14
X0, X1 = x0 - 1, x1 + 1; m = (y0 + y1) // 2
Y0 = y0 - 1; Y1 = y1 + 1
while pl(a[Y0 - 4:Y0, 900]).any(): Y0 -= 1
while pl(a[Y1 + 1:Y1 + 5, 900]).any(): Y1 += 1
while pl(a[m - 60:m - 40, X0 - 4:X0]).all(): X0 -= 1
while pl(a[m - 60:m - 40, X1 + 1:X1 + 5]).all(): X1 += 1
print('inner', x0, y0, x1, y1, 'outer', X0, Y0, X1, Y1)
a[y0:y1 + 1, x0:x1 + 1] = 0; a[Y1 + 25:, X0 + 24:X1 - 15] = 0; a[1000:, 185:] = 0      # the inside; the pad's buttons below
im = cut(a); W, H = 340, (Y0 + Y1) // 2; geo = {}
HL = 812
for n, box, ax, ay in (('tl', (0, 0, X0 + W, HL), X0, Y0), ('tr', (X1 - W, 0, 1920, H), X1, Y0), ('bl', (0, HL, X0 + W, 1088), X0, Y1), ('br', (X1 - W, H, 1920, 1088), X1, Y1)):
    p = im.crop(box); b = p.getbbox(); p = p.crop(b); p.save(f'{O}/{n}.png'); geo[n] = [int(v) for v in (box[0] + b[0] - ax, box[1] + b[1] - ay, p.width, p.height)]
geo['t'], geo['b'], geo['l'], geo['r'] = [int(v) for v in (y0 - Y0, Y1 - y1, x0 - X0, X1 - x1)]
json.dump(geo, open(O + '/panel.json', 'w')); print(geo)
