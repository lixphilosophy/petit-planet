#!/usr/bin/env python3
"""Render the 星海图鉴 map art: per-region base maps, the box background and the star sprite.

Style parameters are documented in docs/starsea-map-style.md; keep the two in step.
Inputs : data/starsea/land-{h83,t31}.png  (1200x1200 land masks, coastline-registered to the
         petitplanetguide.net release maps; pin coordinates in data/starsea_map.json use the same space + 80px padding)
Outputs: assets/starsea/{h83,t31}.webp  (1700x1700 RGBA; canvas = 1360 map px = 1200 + 80 padding each side)
         assets/starsea/bg.webp         (map box background)
         assets/starsea/star.png        (background star sprite, opacity baked in)
Needs numpy, scipy, Pillow.  Usage: python3 scripts/render_starsea.py [--only maps|bg|star]
       New region / test: python3 scripts/render_starsea.py --mask land.png --out map.webp [--seed N]
       (mask: 1200x1200, white = land)
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parent.parent
K = 2            # supersampling: render at 2x the 1360-px map canvas, then downscale
PAD = 80         # empty margin around the 1200-px mask, room for the outer rings/glow
OUT_PX = 1700    # exported map size

def hexc(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)

# ---- map palette -------------------------------------------------------------------
LAND   = hexc('#394e9d')   # wide light stripes of the land
WAVE   = hexc('#151a2d')   # thin dark wave lines
COAST  = hexc('#5ab8ff')   # thick coast line and its glow
RING1  = hexc('#3d76e9')   # 1st thin outer ring
RING2  = hexc('#598afd')   # 2nd thin outer ring
WAVE_OPACITY = 0.35
REGIONS = [('h83', 7), ('t31', 11), ('h84', 5)]   # (code, wave random seed)

def sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def line(c, hw, x, aa=0.6):
    return 1 - sm(hw - aa * K / 2, hw + aa * K / 2, np.abs(x - c))

def waves(h, w, seed):
    """Stacked bands of parallel sine lines. Each band hangs from its own top curve; the next band's
    curve (crest shifted ~half a wave) cuts it off, so lines meet in chevrons and crests alternate."""
    rng = np.random.default_rng(seed)
    s = 8.0 * K; n = 8; H = n * s; nb = int(h // H) + 4          # line spacing 8px, 8 lines per band
    xs = np.arange(w, dtype=float)
    A = rng.uniform(20, 24, nb) * K                               # amplitude
    lam = rng.uniform(400, 450, nb) * K                           # wavelength
    ph = np.cumsum(rng.uniform(0.7, 1.0, nb) * np.pi)             # each band shifted 0.7-1.0 pi from the last
    T = np.array([(k - 2) * H + A[k] * np.sin(2 * np.pi * xs / lam[k] + ph[k]) for k in range(nb)])
    for k in range(1, nb): T[k] = np.maximum(T[k], T[k - 1] + 1.5 * s)
    dT = np.gradient(T, axis=1)
    out = np.zeros((h, w)); ys = np.arange(h, dtype=float)
    for x in range(w):
        k = np.clip(np.searchsorted(T[:, x], ys, side='right') - 1, 0, nb - 1)
        f = (ys - T[k, x]) / s
        d = np.abs(f - np.round(f)) * s / np.sqrt(1 + dT[k, x] ** 2)
        out[:, x] = 1 - sm(0.5 * K, 0.9 * K, d)                   # dark line ~1.4px wide
    return out

def render_map(code, seed, mask=None, out=None):
    m = np.asarray(Image.open(mask or ROOT / f'data/starsea/land-{code}.png').convert('L')) > 127
    m = nd.binary_opening(m, iterations=3)
    lab, nn = nd.label(m); m = lab == (np.argmax(nd.sum(m, lab, range(1, nn + 1))) + 1)
    m = np.pad(m, PAD); N = m.shape[0] * K
    big = np.asarray(Image.fromarray((m * 255).astype('uint8')).resize((N, N), Image.BICUBIC)).astype(float)
    big = nd.gaussian_filter(big, 2.0 * K) > 127
    sd = nd.distance_transform_edt(~big) - nd.distance_transform_edt(big)   # >0 outside the land
    sd = nd.gaussian_filter(sd, 1.0 * K)
    h, w = big.shape

    def ring(r, c):   # offset of the coast by r, closed by c so small bays round off
        dil = nd.distance_transform_edt(~big) <= r
        cl = nd.distance_transform_edt(nd.distance_transform_edt(~dil) <= c) > c
        return nd.gaussian_filter(nd.distance_transform_edt(~cl) - nd.distance_transform_edt(cl), 1.2 * K)

    rgb = np.zeros((h, w, 3)); al = np.zeros((h, w))
    def over(col, a):
        nonlocal rgb, al
        a = np.clip(a, 0, 1); rgb = col * a[..., None] + rgb * (1 - a[..., None]); al = a + al * (1 - a)

    over(RING1, line(0, 1.4 * K, ring(14.5 * K, 10 * K)))   # thin ring ~14px out, ~2.8px wide
    over(RING2, line(0, 1.5 * K, ring(34.5 * K, 22 * K)))   # thin ring ~34px out, ~3px wide
    wv = waves(h, w, seed) * WAVE_OPACITY
    land = LAND * (1 - wv[..., None]) + WAVE * wv[..., None]
    aL = 1 - sm(-9 * K, -8 * K, sd)
    rgb = land * aL[..., None] + rgb * (1 - aL[..., None]); al = aL + al * (1 - aL)
    glow = np.exp(-np.maximum(sd, 0) / (13 * K)) * (1 - sm(30 * K, 44 * K, sd)) * sm(-1 * K, 0.5 * K, sd)
    over(COAST, 0.2 * glow)                                   # soft glow from the coast out to ~the 2nd ring
    over(COAST, line(-4 * K, 4.2 * K, sd, 0.8))               # thick coast line ~8px, just inside the mask edge
    un = np.where(al[..., None] > 1e-4, rgb / np.maximum(al[..., None], 1e-4), 0)
    img = Image.fromarray(np.dstack([np.clip(un, 0, 255), np.clip(al * 255, 0, 255)]).astype('uint8'))
    img.resize((OUT_PX, OUT_PX), Image.LANCZOS).save(out or ROOT / f'assets/starsea/{code}.webp', 'WEBP', quality=90)

# ---- box background ----------------------------------------------------------------
def render_bg(h=1000, w=1300, seed=9):
    rng = np.random.default_rng(seed)
    xx = np.mgrid[0:h, 0:w][1] / max(h, w); t = np.mgrid[0:h, 0:w][0] / h
    n = np.zeros((h, w))
    for s, amp in [(0.35, 1.0), (0.18, 0.5), (0.09, 0.25)]:          # soft low-frequency noise
        f = nd.gaussian_filter(rng.standard_normal((h, w)), s * max(h, w), mode='wrap'); n += amp * f / (f.std() + 1e-9)
    n /= 1.75
    lift = np.clip(t + 0.10 * n + 0.04 * np.sin(xx * 5.3 + 1.1), 0, 1)  # light rises unevenly from the bottom
    k = np.clip((lift - 0.45) / 0.55, 0, 1) ** 2.2                       # eased, not linear
    top, mid, low, glow = hexc('#0d1234'), hexc('#0c1a4c'), hexc('#163a7e'), hexc('#2f5aa8')
    c = top + (mid - top) * np.clip(t / 0.5, 0, 1)[..., None]
    c = c + (low - c) * np.clip(k * 1.6, 0, 1)[..., None]
    c = c + (glow - c) * np.clip((k - 0.55) / 0.45, 0, 1)[..., None]
    c = c * (1 + 0.05 * n[..., None])
    Image.fromarray(np.clip(c, 0, 255).astype('uint8')).save(ROOT / 'assets/starsea/bg.webp', 'WEBP', quality=90)

# ---- star sprite -------------------------------------------------------------------
def render_star(r=24, ss=8, opacity=0.15, halo_k=0.25):
    """Game-style chunky 4-point sparkle (concave sides, slightly rounded tips), pale yellow, faint round halo.
    r=24 sprite px; the page draws it at r/24 of its size (r 8-12 css px)."""
    H = int(np.ceil(r * 2.8)); n = (2 * H + 1) * ss
    yy, xx = (np.mgrid[0:n, 0:n].astype(float) + 0.5) / ss - (H + 0.5)
    m = (np.abs(xx) / r) ** 0.6 + (np.abs(yy) / r) ** 0.6 <= 1
    m = nd.gaussian_filter(m.astype(float), r * 0.04 * ss) > 0.5
    d = (nd.distance_transform_edt(~m) - nd.distance_transform_edt(m)) / ss
    fill = 1 - sm(-0.5, 0.5, d); rim = (1 - sm(0.35, 1.0, np.abs(d + 0.8))) * fill
    dist = np.hypot(xx, yy); halo = (1 - sm(r, r * 2.6, dist)) * 0.55 + np.exp(-dist / (r * 0.9)) * 0.25
    down = lambda a: a.reshape(2 * H + 1, ss, 2 * H + 1, ss).mean((1, 3))
    rgb = np.zeros((2 * H + 1, 2 * H + 1, 3)); al = np.zeros((2 * H + 1, 2 * H + 1))
    for lay, col, k in [(down(halo), hexc('#f0e8a0'), halo_k), (down(fill), hexc('#faec96'), 1), (down(rim), hexc('#ecd25a'), .8)]:
        a = lay * opacity * k; rgb = col * a[..., None] + rgb * (1 - a[..., None]); al = a + al * (1 - a)
    un = np.where(al[..., None] > 1e-5, rgb / np.maximum(al, 1e-5)[..., None], 0)
    Image.fromarray(np.dstack([un.clip(0, 255), (al * 255).clip(0, 255)]).astype('uint8')).save(ROOT / 'assets/starsea/star.png')

if __name__ == '__main__':
    if '--mask' in sys.argv:
        a = sys.argv; render_map(None, int(a[a.index('--seed') + 1]) if '--seed' in a else 1,
                                 mask=a[a.index('--mask') + 1], out=a[a.index('--out') + 1]); print('map', a[a.index('--out') + 1]); sys.exit()
    only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
    if only in (None, 'maps'):
        for code, seed in REGIONS: render_map(code, seed); print('map', code)
    if only in (None, 'bg'): render_bg(); print('bg')
    if only in (None, 'star'): render_star(); print('star')
