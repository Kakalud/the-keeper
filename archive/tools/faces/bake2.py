import os
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, 'assets')
import numpy as np, base64, io, json, cv2
from PIL import Image
import emo
from emo import CAST, prep, landmarks, bend, light, tears, EXPR
BASE = {'keeper': {'corner': (.02, .09), 'lip_lo': -.02}, 'ellis': {}, 'crane': {}, 'wife': {'corner': (0, .05)}}
EXPR['anger'] = {'brow_in': (.03, .2, .06), 'brow_mid': (0, .1), 'brow_out': (0, -.02), 'lid_up': .06, 'corner': (.04, .11), 'lip_up': .03, 'lip_lo': -.04}
def merge(a, b):
    o = dict(a)
    for k, v in b.items():
        if k in o and isinstance(v, tuple): o[k] = tuple(x + y for x, y in zip(o[k], v))
        elif k in o: o[k] = o[k] + v
        else: o[k] = v
    return o
EXPR['sleep'] = {'brow_in': (0, .04, 0), 'brow_mid': (0, .04), 'lid_up': .2, 'corner': (0, .03)}

W = 120
def bust(g, a, lm):
    x0, x1 = lm[:, 0].min(), lm[:, 0].max(); y0, y1 = lm[17:27, 1].min(), lm[:, 1].max()
    fw = x1 - x0; fh = y1 - y0; cx = (x0 + x1) / 2
    cw = fw * 2.9; ch = cw * 1.25; top = y0 - fh * .85
    box = (cx - cw / 2, top, cx + cw / 2, top + ch)
    face = g[int(y0):int(y1), int(x0):int(x1)]
    lo, hi = np.percentile(face, 3), np.percentile(face, 98)
    g = np.clip((g - lo) / max(.05, hi - lo) * .9 + .05, 0, 1)
    g8 = cv2.createCLAHE(1.6, (8, 8)).apply((g * 255).astype(np.uint8))
    pad = 400; H = int(W * 1.25)
    bx = tuple(int(v) + pad for v in box)
    gi = Image.fromarray(np.pad(g8, pad)).crop(bx).resize((W, H), Image.LANCZOS)
    ai = Image.fromarray(np.pad((a * 255).astype(np.uint8), pad)).crop(bx).resize((W, H), Image.LANCZOS)
    chin = (y1 - top) / ch
    al = np.asarray(ai).astype(np.float32)
    n, lab, st, _ = cv2.connectedComponentsWithStats((al > 60).astype(np.uint8))
    if n > 1:
        big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); al = np.where(lab == big, al, 0)
    ys = (np.arange(H) / H)[:, None]
    fade = np.clip(1 - (ys - (chin + .06)) / .2, 0, 1)
    ai = Image.fromarray((al * fade).astype(np.uint8))
    rgba = Image.merge('RGBA', (gi, gi, gi, ai))
    meta = {'hx': round(((cx - box[0]) / cw), 3), 'hy': round((((y0 + y1) / 2 - top) / ch), 3), 'fw': round(fw / cw, 3), 'chin': round((y1 - top) / ch, 3)}
    return rgba, meta

SLOTS = {
  'boy__panic': ('ellis', 'fear', 'fear', False), 'old__calm': ('crane', 'grief', 'neutral', False),
  'ellis__base': ('ellis', 'grief', 'grief', True), 'ellis__tell': ('ellis', 'neutral', 'neutral', False),
  'ellis__down': ('ellis', 'anger', 'anger', False), 'ellis__sleep': ('ellis', 'sleep', 'grief', False),
  'crane__base': ('crane', 'neutral', 'neutral', False), 'crane__promise': ('crane', 'grief', 'neutral', False),
  'crane__silent': ('crane', 'anger', 'anger', False), 'crane__sleep': ('crane', 'sleep', 'grief', False),
  'keeper__anger': ('keeper', 'anger', 'anger', False), 'keeper__grief': ('keeper', 'grief', 'grief', False),
  'keeper__someone': ('keeper', 'neutral', 'anger', False), 'keeper__sorry': ('keeper', 'grief', 'grief', True),
  'wife__faded': ('wife', 'neutral', 'grief', False), 'wife__alive': ('wife', 'neutral', 'neutral', False),
}
cache = {}; out = {}; meta = {}
for slot, (who, ex, li, te) in SLOTS.items():
    if who not in cache:
        g, a = prep(CAST[who]); lm = landmarks((g * 255).astype(np.uint8))
        d = np.linalg.norm(lm[36:42].mean(0) - lm[42:48].mean(0)); cache[who] = (g, a, lm, d)
    g, a, lm, d = cache[who]
    gw, p = bend(g, lm, merge(EXPR[ex], BASE.get(who, {}))); gc = light(gw, li)
    if te: gc = tears(gc, p, d)
    im, m = bust(gc, a, lm)
    im.save(os.path.join(HERE,'out',f'{slot}.png'))
    b = io.BytesIO(); im.save(b, 'WEBP', quality=72, method=6)
    out[slot] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(); meta[who] = m
json.dump({'img': out, 'meta': meta}, open(os.path.join(HERE,'out','baked.json'), 'w'))
print(len(out), sum(len(v) for v in out.values()), meta)
