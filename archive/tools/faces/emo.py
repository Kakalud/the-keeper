import os
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, 'assets')
import numpy as np, cv2
from PIL import Image, ImageFilter, ImageDraw, ImageFont
from rembg import remove, new_session
from skimage.transform import PiecewiseAffineTransform, warp
SES = new_session('u2net_human_seg')
DARK = (22, 20, 19); LIGHT = (214, 205, 182); RED = (176, 54, 42)
SG = Image.open(os.path.join(ASSETS,'sg.png')).convert('RGB'); SG2 = Image.open(os.path.join(ASSETS,'sg2.png')).convert('RGB')
def tile(img, c, r=0): return img.crop((c*256, r*256, c*256+256, r*256+256))
CAST = {'keeper': tile(SG2, 3), 'ellis': tile(SG, 2, 2), 'crane': tile(SG, 0, 1), 'wife': tile(SG, 1, 0)}

FM = cv2.face.createFacemarkLBF(); FM.loadModel(os.path.join(ASSETS,'lbfmodel.yaml'))
HC = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

def landmarks(g8):
    faces = HC.detectMultiScale(g8, 1.1, 5, minSize=(120, 120))
    if len(faces) == 0: raise RuntimeError('no face')
    f = max(faces, key=lambda r: r[2] * r[3])
    ok, lm = FM.fit(g8, np.array([f]))
    return np.array(lm[0]).reshape(-1, 2).astype(np.float64)

EXPR = {
 'neutral': {},
 'anger':  {'brow_in': (.0, .13, .06), 'brow_mid': (0, .07), 'brow_out': (0, -.02), 'lid_up': .045, 'corner': (.03, .07), 'lip_up': .02, 'lip_lo': -.03},
 'grief':  {'brow_in': (.03, -.14, 0), 'brow_mid': (0, -.05), 'brow_out': (0, .06), 'lid_up': .035, 'corner': (.0, .12), 'lip_lo': .02},
 'fear':   {'brow_in': (.02, -.16, 0), 'brow_mid': (0, -.15), 'brow_out': (0, -.10), 'lid_up': -.05, 'lid_lo': .025, 'corner': (-.05, .04), 'jaw': .14},
}

def bend(img, lm, e):
    p = lm.copy(); d = np.linalg.norm(lm[36:42].mean(0) - lm[42:48].mean(0)); cx = lm[27, 0]
    def mv(i, dx, dy):  # dx>0 moves toward the centre line
        s = 1 if p[i, 0] < cx else -1; p[i, 0] += s * dx * d; p[i, 1] += dy * d
    if 'brow_in' in e:
        dx, dy, _ = e['brow_in']
        for i in (21, 22): mv(i, dx, dy)
        for i in (20, 23): mv(i, dx * .6, dy * .7)
    if 'brow_mid' in e:
        for i in (19, 24): mv(i, 0, e['brow_mid'][1])
    if 'brow_out' in e:
        for i in (17, 18, 25, 26): mv(i, 0, e['brow_out'][1])
    if 'lid_up' in e:
        for i in (37, 38, 43, 44): mv(i, 0, e['lid_up'])
    if 'lid_lo' in e:
        for i in (40, 41, 46, 47): mv(i, 0, e['lid_lo'])
    if 'corner' in e:
        dx, dy = e['corner']
        for i in (48, 60, 54, 64): mv(i, dx, dy)
        for i in (49, 59, 53, 55): mv(i, dx * .5, dy * .6)
    if 'lip_up' in e:
        for i in (50, 51, 52, 61, 62, 63): mv(i, 0, e['lip_up'])
    if 'lip_lo' in e:
        for i in (56, 57, 58, 65, 66, 67): mv(i, 0, e['lip_lo'])
    if 'jaw' in e:
        j = e['jaw']
        for i in (56, 57, 58, 65, 66, 67): mv(i, 0, j)
        for i in (55, 59): mv(i, 0, j * .7)
        for i in range(5, 12): mv(i, 0, j * (1 - abs(i - 8) / 4) * .9)
    h, w = img.shape[:2]
    border = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w / 2, 0), (w / 2, h - 1), (0, h / 2), (w - 1, h / 2)]
    src = np.vstack([lm, border]); dst = np.vstack([p, border])
    t = PiecewiseAffineTransform(); t.estimate(dst, src)
    out = warp(img, t, output_shape=img.shape, mode='edge')
    if 'jaw' in e:  # dark open mouth
        mouth = p[60:68].astype(np.int32)
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).polygon([tuple(x) for x in mouth], fill=255)
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255
        out = out * (1 - m * .9)
    return out, p

def light(g, mode):
    h, w = g.shape; Y, X = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    if mode == 'anger': m = .55 + .6 * np.clip((Y - .1) / .7, 0, 1)
    elif mode == 'grief': m = (1 - .45 * np.clip((Y - .3) / .6, 0, 1)) * .88
    elif mode == 'fear': m = .5 + .75 * np.clip(1 - X * 1.3, 0, 1)
    else: m = 1 - .35 * np.clip((X - .45) / .5, 0, 1)
    return np.clip(g * m, 0, 1)

def tears(g, p, d):
    for i in (40, 47):
        x, y = p[i]
        for k in range(int(d * 1.1)):
            yy, xx = int(y + 6 + k), int(x + np.sin(k / 6) * 2)
            if 0 <= yy < g.shape[0]: g[yy, xx - 2:xx + 3] = np.maximum(g[yy, xx - 2:xx + 3], 1.0)
    return g

def prep(im):
    big = im.resize((512, 512), Image.LANCZOS)
    a = np.asarray(remove(big, session=SES).split()[-1]).astype(np.float32) / 255
    g = np.asarray(big.convert('L')).astype(np.float32) / 255
    v = g[a > .5]; lo, hi = np.percentile(v, 3), np.percentile(v, 97)
    return np.clip((g - lo) / (hi - lo), 0, 1), a

def finish(g, a, W=72, lm=None):
    if lm is not None:
        x0, x1 = lm[:, 0].min(), lm[:, 0].max(); y0, y1 = lm[17:27, 1].min(), lm[:, 1].max()
        fw = x1 - x0; cx = (x0 + x1) / 2; cw = fw * 1.75; ch = cw * 6 / 5; top = y0 - (y1 - y0) * .95
        box = (int(cx - cw / 2), int(top), int(cx + cw / 2), int(top + ch))
        face = g[int(y0):int(y1), int(x0):int(x1)]
        lo, hi = np.percentile(face, 4), np.percentile(face, 98)
        g = np.clip((g - lo) / max(.05, hi - lo) * .85 + .1, 0, 1)
    else:
        ys, xs = np.where(a > .5); cx = (xs.min() + xs.max()) / 2; top = ys.min()
        cw = (xs.max() - xs.min()) * 1.08; ch = cw * 6 / 5
        box = (int(cx - cw / 2), int(top - ch * .04), int(cx + cw / 2), int(top - ch * .04 + ch))
    g8 = (g * 255).astype(np.uint8); g8 = cv2.createCLAHE(2.0, (6, 6)).apply(g8)
    H = int(W * 6 / 5)
    pad = 200; gp = np.pad(g8, pad); ap = np.pad((a * 255).astype(np.uint8), pad); box = tuple(v + pad for v in box)
    gi = np.asarray(Image.fromarray(gp).crop(box).resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    ai = np.asarray(Image.fromarray(ap).crop(box).resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    f = np.where(ai > .5, gi, 0); out = np.zeros_like(f, bool); h, w = f.shape
    for y in range(h):
        for x in range(w):
            o = f[y, x] > .5; out[y, x] = o; e = (f[y, x] - o) / 8
            for dx, dy in ((1, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (0, 2)):
                X2, Y2 = x + dx, y + dy
                if 0 <= X2 < w and Y2 < h: f[Y2, X2] += e
    return out

def col(mask, fg=LIGHT):
    o = np.zeros(mask.shape + (3,), np.uint8); o[:] = DARK; o[mask] = fg; return Image.fromarray(o)

if __name__ == '__main__':
    import json
    out = {}
    for name, im in CAST.items():
        g, a = prep(im); g8 = (g * 255).astype(np.uint8); lm = landmarks(g8)
        d = np.linalg.norm(lm[36:42].mean(0) - lm[42:48].mean(0))
        for ex in ('neutral', 'anger', 'grief', 'fear'):
            gw, p = bend(g, lm, EXPR[ex])
            out[(name, ex, 'bend')] = col(finish(light(gw, 'neutral'), a, lm=lm))
            out[(name, ex, 'light')] = col(finish(light(g, ex), a, lm=lm))
            gc = light(gw, ex)
            if ex == 'grief': gc = tears(gc, p, d)
            out[(name, ex, 'both')] = col(finish(gc, a, lm=lm), RED if (name == 'keeper' and ex == 'anger') else LIGHT)
        print(name, 'ok')
    import pickle; pickle.dump(out, open(os.path.join(HERE,'out','emo.pkl'), 'wb'))
