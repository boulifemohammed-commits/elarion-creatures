#!/usr/bin/env python3
"""Seamless, painterly building textures for the six regions. Original, procedural (numpy + Pillow).
Usage: make_textures.py OUTDIR [SIZE]"""
import os, sys, json, zlib
import numpy as np
from PIL import Image

N = int(sys.argv[2]) if len(sys.argv) > 2 else 1024
yy, xx = np.mgrid[0:N, 0:N] / N

def noise(rng, f, fy=None):
    """periodic value noise, f x fy cells"""
    fy = fy or f
    g = rng.random((fy, f))
    x = xx * f; y = yy * fy
    ix = x.astype(int); iy = y.astype(int); tx = x - ix; ty = y - iy
    tx = tx*tx*(3-2*tx); ty = ty*ty*(3-2*ty)
    a = g[iy % fy, ix % f]; b = g[iy % fy, (ix+1) % f]
    c = g[(iy+1) % fy, ix % f]; d = g[(iy+1) % fy, (ix+1) % f]
    return (a*(1-tx)+b*tx)*(1-ty) + (c*(1-tx)+d*tx)*ty

def fbm(rng, f, oct=4, fy=None):
    s = 0; a = 1; t = 0
    for i in range(oct):
        s += a*noise(rng, f << i, (fy or f) << i); t += a; a *= .55
    return s/t

def sm(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

def warp(rng, amp, f=5):
    return xx + amp*(fbm(rng, f, 3)-.5), yy + amp*(fbm(rng, f, 3)-.5)

# ---- patterns: each returns (height, cell_id_random, joint_mask) ----
def blocks(rng, cols, rows, gap=.012, bevel=.03, wob=.012, stagger=True, jitter=.25):
    u, v = warp(rng, wob)
    r = np.floor(v*rows).astype(int) % rows
    off = (rng.random(rows)-.5)*jitter + (np.arange(rows) % 2)*.5*stagger
    x = u*cols + off[r]; c = np.floor(x).astype(int) % cols
    fx = x % 1; fy = (v*rows) % 1
    d = np.minimum(np.minimum(fx, 1-fx)/cols, np.minimum(fy, 1-fy)/rows)
    ids = rng.random((rows, cols))[r, c]
    return sm(gap*.5, gap*.5+bevel, d), ids, 1-sm(gap*.35, gap*.65, d)

def cobble(rng, n, gap=.06, bevel=.35, wob=.03):
    u, v = warp(rng, wob, 7)
    px = rng.random((n, n)); py = rng.random((n, n)); idv = rng.random((n, n))
    x = u*n; y = v*n; ix = np.floor(x).astype(int); iy = np.floor(y).astype(int)
    d1 = np.full((N, N), 9.); d2 = d1.copy(); ids = np.zeros((N, N))
    for j in (-2, -1, 0, 1, 2):
        for i in (-2, -1, 0, 1, 2):
            cx = (ix+i) % n; cy = (iy+j) % n
            d = np.hypot(x-(ix+i+.15+.7*px[cy, cx]), y-(iy+j+.15+.7*py[cy, cx]))
            m = d < d1
            d2 = np.where(m, d1, np.minimum(d2, d)); ids = np.where(m, idv[cy, cx], ids); d1 = np.minimum(d1, d)
    e = d2-d1
    return sm(gap, gap+bevel, e), ids, 1-sm(gap*.6, gap*1.2, e)

def scales(rng, cols, rows, shape='round'):
    """overlapping roof tiles; rows must be even"""
    u, v = warp(rng, .006)
    y = v*rows; h = np.zeros((N, N)); ids = np.zeros((N, N)); done = np.zeros((N, N), bool)
    idg = rng.random((rows, cols)); joint = np.zeros((N, N))
    base = np.floor(y).astype(int)
    for k in (-1, 0):                      # the row above overlaps the one below
        r = base+k; x = u*cols + (r % 2)*.5
        c = np.floor(x).astype(int); fx = x-c-.5; t = y-r
        if shape == 'round':   low = 1 + .5*np.sqrt(np.clip(1-(2*fx)**2, 0, 1))
        elif shape == 'point': low = 1 + .6*(1-np.abs(2*fx))
        else:                  low = 1.18 + 0*fx
        inside = (t <= low) & ~done
        val = .25 + .75*np.clip(t/low, 0, 1)
        val *= .72 + .28*sm(0, .09, .5-np.abs(fx))
        h = np.where(inside, val, h); ids = np.where(inside, idg[r % rows, c % cols], ids)
        joint = np.where(inside, np.maximum(1-sm(0, .07, low-t), 1-sm(0, .035, .5-np.abs(fx))), joint)
        done |= inside
    return h, ids, joint

def planks(rng, n, vertical=True, round_=False):
    u, v = (xx, yy) if vertical else (yy, xx)
    u = u + .008*(noise(rng, 3)-.5)
    x = u*n; c = np.floor(x).astype(int) % n; fx = x % 1
    prof = np.sqrt(np.clip(1-(2*fx-1)**2, 0, 1)) if round_ else sm(0, .09, np.minimum(fx, 1-fx))
    phase = rng.random(n)[c]; w = fbm(rng, 4, 3)
    grain = .5+.5*np.sin(2*np.pi*(fx*3 + w*4 + phase*7))
    grain = grain*.5 + .5*(noise(rng, n*24, 6) if vertical else noise(rng, 6, n*24))
    ids = rng.random(n)[c]
    return prof*.9 + grain*.1, ids*.7+grain*.3, 1-sm(.01, .04, np.minimum(fx, 1-fx))

def plaster(rng):
    h = fbm(rng, 6, 6)
    return h, fbm(rng, 3, 3), np.zeros((N, N))

def marble(rng, tiles):
    w = fbm(rng, 4, 5); w2 = fbm(rng, 3, 5)
    vein = np.maximum(1-sm(0, .12, np.abs(np.sin(2*np.pi*(xx+2*yy+w*2.2)))),
                      (1-sm(0, .08, np.abs(np.sin(2*np.pi*(2*xx-yy+w2*2.6)))))*.6)
    d = np.minimum((xx*tiles) % 1, 1-(xx*tiles) % 1); d = np.minimum(d, np.minimum((yy*tiles) % 1, 1-(yy*tiles) % 1))/tiles
    ck = (np.floor(xx*tiles)+np.floor(yy*tiles)) % 2
    return sm(.001, .012, d)*.97 + .03*w, ck*.6+w*.4, np.maximum(vein*.75, 1-sm(.0015, .004, d))

def ornament(rng, n, motif):
    """carved tiling panel with a raised inlay; returns joint = inlay mask"""
    x = (xx*n) % 1 - .5; y = (yy*n) % 1 - .5
    r = np.hypot(x, y); a = np.arctan2(y, x)
    line = lambda d, w: 1-sm(w, w+.012, np.abs(d))
    frame = line(np.maximum(np.abs(x), np.abs(y))-.455, .018)
    if motif == 'leaf':
        m = np.maximum(line(r-.3*np.abs(np.cos(2*a))-.06, .02), line(r-.4, .012))
    elif motif == 'snow':
        star = (1-sm(.0, .014, np.abs(np.sin(3*a))*r-.012))*(r < .38)
        m = np.maximum(star, line(np.abs(x)+np.abs(y)-.44, .012))
    elif motif == 'sun':
        m = np.maximum.reduce([line(r-.16, .022), ((np.cos(12*a) > .55) & (r > .22) & (r < .37))*1., line(r-.41, .012)])
    elif motif == 'flame':
        m = np.maximum(line(r-.22-.13*np.maximum(np.cos(6*a), 0)**3, .022), line(np.abs(x)+np.abs(y)-.5, .014))
    elif motif == 'vine':
        m = np.maximum(line(r-.24-.07*np.sin(5*a+r*18), .018), line(np.hypot(np.abs(x)-.5, np.abs(y)-.5)-.2, .018))
    else:  # sky: interlocking rings
        m = np.maximum.reduce([line(r-.34, .015), line(np.hypot(np.abs(x)-.5, y)-.3, .015), line(np.hypot(x, np.abs(y)-.5)-.3, .015)])
    m = np.clip(np.maximum(m, frame), 0, 1)
    return .35+.55*m+.1*fbm(rng, 8, 3), fbm(rng, 3, 3), m

def rgb(h): return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)])/255

def paint(rng, pat, cols, joint, accent=None, speckle=.05, over=None, glow=None):
    h, ids, j = pat
    c0, c1, c2 = map(rgb, cols)
    t = np.clip(ids + (fbm(rng, 5, 4)-.5)*.9, 0, 1)[..., None]
    col = np.where(t < .5, c0+(c1-c0)*(t*2), c1+(c2-c1)*(t*2-1))
    # soft hand-painted light: brighter top edges, cool shadows
    top = np.clip((h-np.roll(h, N//180, 0))*2.2, -1, 1)[..., None]
    col = col + np.where(top > 0, top*np.array([.20, .18, .12]), top*np.array([.17, .18, .13]))
    col *= (.80+.20*np.clip(h, 0, 1))[..., None]
    col *= 1 + ((noise(rng, N//4)-.5)*speckle*2)[..., None]
    col = col*(1-j[..., None]) + rgb(joint)*j[..., None]
    rough = .82 - .08*ids + .1*j
    height = h*(1-.6*j)
    if accent:      # inlay or moss/snow/sand settling
        col_a, kind = accent
        if kind == 'inlay':
            mask = j; col = col*(1-mask[..., None]) + (rgb(col_a)*(.75+.45*fbm(rng, 16, 3))[..., None])*mask[..., None]
            rough = np.where(mask > .5, .35, rough); height = h
        else:
            mask = .85*sm(.60, .74, fbm(rng, 7, 5) + j*.16 - .04)
            col = col*(1-mask[..., None]) + (rgb(col_a)*(.85+.3*fbm(rng, 24, 3))[..., None])*mask[..., None]
            height = height + .12*mask
    if glow:        # molten cracks
        g = (j*sm(.38, .62, fbm(rng, 4, 3)))[..., None]
        col = col*(1-g) + rgb(glow)*g
    return np.clip(col, 0, 1), np.clip(height, 0, 1.2), np.clip(rough, .15, 1)

def timber(rng, base, wood):
    """half-timbered wall: plaster panels with beams and braces"""
    col, h, ro = paint(rng, plaster(rng), base, base[0])
    u, v = warp(rng, .006)
    cell = lambda t, n: ((t*n+.5) % 1 - .5)/n
    d = np.minimum(np.abs(cell(u, 2)), np.abs(cell(v, 2)))
    a = (u*2) % 1; b = (v*2) % 1
    diag = np.where((np.floor(u*2)+np.floor(v*2)) % 2 == 0, np.abs(a-b), np.abs(a+b-1))/2.83
    m = 1-sm(0, .004, np.minimum(d-.032, diag-.022))
    wc, wh, wr = paint(rng, planks(rng, 12), wood, wood[0])
    sh = np.roll(m, N//90, 0)*(1-m)
    col = col*(1-.3*sh[..., None]); col = col*(1-m[..., None])+wc*m[..., None]
    return col, h*.4*(1-m)+(.6+.3*wh)*m, ro

def normal_map(h, strength):
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*strength*N/1024
    dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*strength*N/1024
    n = np.stack([-dx, dy, np.ones_like(h)], -1)      # OpenGL / Godot convention (+Y up)
    return n/np.linalg.norm(n, axis=-1, keepdims=True)*.5+.5

def save(a, path, q):
    Image.fromarray((a*255+.5).astype(np.uint8)).save(path, quality=q, subsampling=0)

# ---- the six regions ----
# base: house plaster, wood, roof, stone, palace stone, metal/inlay, settle(moss/snow...), motif
R = {
 'verdania':  dict(plaster=('e6d5ad','efe2c0','f6ecd2'), wood=('5a3a22','7a5030','95683f'), roof=('8c3b2a','b3522f','cf7442'),
                   stone=('8f8a72','ada78b','c9c1a0'), noble=('cfc8b0','e4ddc4','f3eedb'), metal='d8b04a', settle='6f9a3a', motif='leaf'),
 'frostheim': dict(plaster=('b9c3cc','ccd5dc','e1e8ee'), wood=('3c2c26','55403a','6e5448'), roof=('2f3f57','435874','5b7490'),
                   stone=('59667a','77869a','98a7b8'), noble=('a9c6dc','c7def0','e8f5fd'), metal='c9d8e6', settle='eef5fb', motif='snow'),
 'solhara':   dict(plaster=('c9925a','dcaa6c','ecc588'), wood=('6b4526','8e6034','ab7b45'), roof=('a65a2e','c9773b','e09a55'),
                   stone=('b08452','c9a06a','dfbb85'), noble=('e3cfa0','f0e0b6','faf0d0'), metal='1f9d98', settle='e5c789', motif='sun'),
 'ignivar':   dict(plaster=('4a3735','5e4541','74554d'), wood=('231815','38241d','4f3126'), roof=('4a1a18','6e2720','93372a'),
                   stone=('26232a','38333b','4d464e'), noble=('17141c','28222f','3e3448'), metal='c07a2c', settle='6b5d5a', motif='flame', glow='ff7a1f'),
 'sylvaris':  dict(plaster=('8fa386','a7ba9a','c2d1b0'), wood=('3f3022','5b4630','7b6141'), roof=('1f5a4c','2f7d64','55a27a'),
                   stone=('5f6e63','7d8d7c','9daa93'), noble=('b7c6b4','d2ddc9','e9efe0'), metal='9a6fd0', settle='3f7a45', motif='vine'),
 'aetherion': dict(plaster=('dfe3ee','eceff6','f8f9fc'), wood=('8d7764','ab9480','c8b29b'), roof=('2f6fb5','4a92d4','7dbdea'),
                   stone=('b9bfd2','d0d5e3','e6e9f2'), noble=('e4e6f0','f2f3f8','fdfdff'), metal='e2b84e', settle='c5dcf5', motif='sky'),
}

def build(name, p, rng):
    ice = name == 'frostheim'; hot = name == 'ignivar'; J = p['stone'][0]
    dark = '%02x%02x%02x' % tuple(int(v*150) for v in rgb(J))
    g = p.get('glow')
    moss = lambda: (p['settle'], 'settle')
    if name in ('verdania', 'sylvaris'): yield 'house_wall', timber(rng, p['plaster'], p['wood']), 3
    elif ice: yield 'house_wall', paint(rng, planks(rng, 7, False, True), p['wood'], '1a1312', moss()), 5
    elif hot: yield 'house_wall', paint(rng, blocks(rng, 6, 10), p['plaster'], dark), 4
    elif name == 'solhara': yield 'house_wall', paint(rng, plaster(rng), p['plaster'], p['plaster'][0]), 3
    else: yield 'house_wall', paint(rng, blocks(rng, 4, 8, .007, .02, .004), p['plaster'], p['stone'][1]), 3
    shape = {'sylvaris':'point', 'ignivar':'point', 'frostheim':'flat'}.get(name, 'round')
    yield 'house_roof', paint(rng, scales(rng, 8, 10, shape), p['roof'], dark, moss() if name in ('frostheim', 'sylvaris') else None), 5
    yield 'house_wood', paint(rng, planks(rng, 8), p['wood'], dark), 3
    yield 'temple_wall', paint(rng, blocks(rng, 3, 6, .009, .035), p['stone'], dark, moss() if name in ('verdania', 'sylvaris') else None, glow=g), 5
    yield 'temple_floor', paint(rng, blocks(rng, 4, 4, .008, .02, .004, False, 0), p['stone'], dark, glow=g), 4
    yield 'palace_wall', paint(rng, blocks(rng, 2, 4, .005, .018, .003), p['noble'], p['stone'][1] if not hot else '0c0a10'), 4
    yield 'palace_floor', paint(rng, marble(rng, 4), p['noble'], p['metal']), 2
    yield 'palace_trim', paint(rng, ornament(rng, 4, p['motif']), p['noble'] if not hot else p['stone'], J, (p['metal'], 'inlay')), 4
    yield 'city_paving', paint(rng, cobble(rng, 8), p['stone'], dark, moss() if name != 'aetherion' else None, glow=g), 6
    yield 'city_rampart', paint(rng, blocks(rng, 4, 7, .012, .045, .022), p['stone'], dark, moss()), 6

if __name__ == '__main__':
    out = sys.argv[1]; index = {}
    for name, p in R.items():
        os.makedirs(f'{out}/{name}', exist_ok=True); index[name] = []
        rng = np.random.default_rng(zlib.crc32(name.encode()))
        for part, (col, h, ro), k in build(name, p, rng):
            base = f'{out}/{name}/{part}'
            save(col, base+'_albedo.jpg', 90)
            save(normal_map(h, 2.2*k), base+'_normal.jpg', 92)
            save(ro, base+'_rough.jpg', 85)
            index[name].append(part)
        print(name, flush=True)
    json.dump({'size': N, 'maps': ['albedo', 'normal', 'rough'], 'regions': index}, open(out+'/index.json', 'w'), indent=1)
