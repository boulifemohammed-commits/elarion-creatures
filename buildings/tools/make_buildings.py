#!/usr/bin/env python3
"""Sixteen building types for each region as self-contained GLB files.
Usage: make_buildings.py TEXTURES_DIR OUT_DIR   (numpy + Pillow)"""
import sys, os, io, json, struct
import numpy as np
from PIL import Image

TILE = 2.5   # metres covered by one texture repeat

class Mesh:
    def __init__(s): s.parts = {}
    def poly(s, mat, pts, out):
        """convex polygon; wound so its normal agrees with `out`; UVs from world metres"""
        p = np.array(pts, float)
        n = sum(np.cross(p[i], p[(i+1) % len(p)]) for i in range(len(p)))
        l = np.linalg.norm(n)
        if l < 1e-9: return
        n /= l
        if n @ np.array(out, float) < 0: p = p[::-1]; n = -n
        u = np.cross((0, 1, 0), n) if abs(n[1]) < .99 else np.array((1., 0, 0))
        u = u/np.linalg.norm(u); v = np.cross(n, u)
        P, N, U, I = s.parts.setdefault(mat, ([], [], [], []))
        b = len(P)
        for q in p: P.append(q); N.append(n); U.append((q @ u/TILE, -(q @ v)/TILE))
        for i in range(1, len(p)-1): I += [b, b+i, b+i+1]
    def box(s, mat, cx, y0, cz, w, h, d, top=None):
        x0, x1, z0, z1, y1 = cx-w/2, cx+w/2, cz-d/2, cz+d/2, y0+h
        s.poly(mat, [(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)], (0,0,1))
        s.poly(mat, [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)], (0,0,-1))
        s.poly(mat, [(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)], (-1,0,0))
        s.poly(mat, [(x1,y0,z0),(x1,y0,z1),(x1,y1,z1),(x1,y1,z0)], (1,0,0))
        s.poly(top or mat, [(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)], (0,1,0))
    def gable(s, roof, wall, cx, y, cz, w, h, d, eave=.45):
        """ridge runs along x"""
        x0, x1 = cx-w/2, cx+w/2; a, b = cz-d/2-eave, cz+d/2+eave
        for z, sz in ((a, -1), (b, 1)):
            s.poly(roof, [(x0-eave,y,z),(x1+eave,y,z),(x1+eave,y+h,cz),(x0-eave,y+h,cz)], (0,1,sz))
            s.poly(roof, [(x0-eave,y,z),(x1+eave,y,z),(x1+eave,y+h,cz),(x0-eave,y+h,cz)], (0,-1,-sz))
        for x, sx in ((x0, -1), (x1, 1)):
            s.poly(wall, [(x,y,cz-d/2),(x,y,cz+d/2),(x,y+h*(1-eave/(d/2+eave)),cz)], (sx,0,0))
    def lathe(s, mat, cx, cz, profile, seg=16, phase=0):
        """surface of revolution; profile = [(radius, height), ...] bottom to top"""
        for (r0, y0), (r1, y1) in zip(profile, profile[1:]):
            for i in range(seg):
                a, b = [phase + 2*np.pi*k/seg for k in (i, i+1)]; m = (a+b)/2
                q = [(cx+r*np.cos(t), y, cz+r*np.sin(t)) for r, y, t in ((r0,y0,a),(r0,y0,b),(r1,y1,b),(r1,y1,a))]
                out = (np.cos(m)*(y1-y0), r0-r1, np.sin(m)*(y1-y0))
                if r1 < 1e-6: q = q[:3]
                s.poly(mat, q, out)
    def column(s, mat, trim, x, z, y, h, r):
        s.box(trim, x, y, z, r*2.8, .3, r*2.8)
        s.lathe(mat, x, z, [(r, y+.3), (r*.82, y+h-.3)], 12)
        s.box(trim, x, y+h-.3, z, r*2.8, .3, r*2.8)

STYLE = {'verdania': 'gable', 'frostheim': 'steep', 'solhara': 'dome', 'ignivar': 'tiered', 'sylvaris': 'spire', 'aetherion': 'dome'}

def dome(m, mat, trim, x, z, y, r):
    m.lathe(trim, x, z, [(r*1.08, y), (r*1.08, y+r*.18)], 20)
    m.poly(trim, [(x+r*1.08*np.cos(a), y+r*.18, z+r*1.08*np.sin(a)) for a in np.linspace(0, 2*np.pi, 20, endpoint=False)], (0,1,0))
    m.lathe(mat, x, z, [(r*np.cos(t)*(1+.12*np.sin(2*t)), y+r*.18+r*np.sin(t)) for t in np.linspace(0, np.pi/2, 9)], 20)
    m.lathe(trim, x, z, [(r*.09, y+r*1.15), (0, y+r*1.6)], 8)

def roof(m, st, wall, cx, y, cz, w, d):
    R = 'house_roof'
    if st in ('gable', 'steep'):
        m.gable(R, wall, cx, y, cz, w, d*(.45 if st == 'gable' else .75), d)
    elif st == 'dome':
        m.box('palace_trim', cx, y, cz, w+.3, .45, d+.3, top='city_paving')
        dome(m, R, 'palace_trim', cx, cz, y+.45, min(w, d)*.34)
    elif st == 'tiered':
        h = y
        for k, f in enumerate((1.0, .66, .36)):
            a, b = w*f/2+.6, d*f/2+.6; rise = min(w, d)*.17
            base = [(cx-a,h,cz-b),(cx+a,h,cz-b),(cx+a,h,cz+b),(cx-a,h,cz+b)]
            top = [(cx-a*.55,h+rise,cz-b*.55),(cx+a*.55,h+rise,cz-b*.55),(cx+a*.55,h+rise,cz+b*.55),(cx-a*.55,h+rise,cz+b*.55)]
            for i, o in enumerate(((0,1,-1),(1,1,0),(0,1,1),(-1,1,0))):
                m.poly(R, [base[i], base[(i+1)%4], top[(i+1)%4], top[i]], o)
            m.poly('palace_trim', base, (0,-1,0)); m.poly(R, top, (0,1,0)); h += rise
    else:   # spire
        r = np.hypot(w, d)/2*1.04
        m.lathe(R, cx, cz, [(r, y), (r*.62, y+r*.55), (r*.25, y+r*1.3), (0, y+r*2.1)], 16)
        m.poly('house_wood', [(cx+r*np.cos(a), y, cz+r*np.sin(a)) for a in np.linspace(0, 2*np.pi, 16, endpoint=False)], (0,-1,0))

def door(m, x, z, w, h, y=0, trim='house_wood'):
    m.box('house_wood', x, y, z+.06, w, h, .12)
    for dx in (-w/2-.1, w/2+.1): m.box(trim, x+dx, y, z+.1, .2, h, .2)
    m.box(trim, x, y+h, z+.12, w+.6, .25, .24)

def window(m, x, y, z, w=.9, h=1.1, side=False, trim='house_wood'):
    def b(mat, du, dy, dn, bw, bh, bd):
        if side: s = np.sign(x); m.box(mat, x+s*dn, y+dy, z+du, bd, bh, bw)
        else:    s = np.sign(z); m.box(mat, x+du, y+dy, z+s*dn, bw, bh, bd)
    b('glass', 0, 0, .03, w, h, .06); b(trim, 0, -.14, .1, w+.3, .14, .2); b(trim, 0, h, .08, w+.3, .14, .16)
    for du in (-w/2-.06, 0, w/2+.06): b(trim, du, 0, .07, .12 if du else .07, h, .14)

def house(name):
    m = Mesh(); st = STYLE[name]; W, H, D = 7, 3.2, 5.5
    m.box('temple_floor', 0, 0, 0, W+.4, .4, D+.4)
    m.box('house_wall', 0, .4, 0, W, H, D)
    for x in (-W/2, W/2):
        for z in (-D/2, D/2): m.box('house_wood', x, .4, z, .28, H, .28)
    door(m, -1.4, D/2, 1.2, 2.2, .4)
    for x in (.6, 2.4): window(m, x, 1.5, D/2)
    for x in (-2, 2): window(m, x, 1.5, -D/2)
    for x in (-W/2, W/2): window(m, x, 1.5, 0, side=True)
    m.box('temple_floor', -1.4, 0, D/2+.55, 1.8, .2, .7)
    roof(m, st, 'house_wall', 0, .4+H, 0, W, D)
    if st in ('gable', 'steep'): m.box('temple_wall', 2.2, .4+H, -.9, .8, 3.4 if st == 'gable' else 4.4, .8)
    return m

def temple(name):
    m = Mesh(); st = STYLE[name]
    for k in range(4): m.box('temple_floor', 0, k*.35, 0, 15-k*.9, .35, 19-k*.9)
    y = 1.4; H = 6
    for x in (-5, -2.5, 2.5, 5):
        m.column('palace_wall', 'palace_trim', x, 6.6, y, H, .45)
    for z in (-6.6, -3.3, 0, 3.3):
        for x in (-5, 5): m.column('palace_wall', 'palace_trim', x, z, y, H, .45)
    m.box('temple_wall', 0, y, -1.8, 7.2, H, 9)
    door(m, 0, 2.7, 2.2, 3.8, y, 'palace_trim')
    for z in (-4.5, -1.5, .9):
        for x in (-3.6, 3.6): window(m, x, y+2.2, z, .8, 2, True, 'palace_trim')
    m.box('palace_trim', 0, y+H, 0, 11.4, .8, 15, top='temple_floor')
    roof(m, st if st != 'spire' else 'gable', 'temple_wall', 0, y+H+.8, 0, 10.6, 14)
    if st == 'spire':
        for x in (-4, 4):
            m.lathe('house_roof', x, 6, [(1.1, y+H+.8), (0, y+H+5.5)], 12)
    return m

def tower(m, st, x, z, r, h):
    m.lathe('city_rampart', x, z, [(r*1.12, 0), (r, 1.2), (r, h)], 16)
    m.lathe('palace_trim', x, z, [(r, h), (r*1.18, h+.35), (r*1.18, h+.8)], 16)
    y = h+.8
    cap = [(x+r*1.18*np.cos(a), y, z+r*1.18*np.sin(a)) for a in np.linspace(0, 2*np.pi, 16, endpoint=False)]
    m.poly('city_paving', cap, (0,1,0))
    if st == 'dome': dome(m, 'house_roof', 'palace_trim', x, z, y, r*.95)
    elif st == 'tiered':
        m.lathe('house_roof', x, z, [(r*1.4, y), (r*.7, y+r*.8), (r*.95, y+r*.85), (0, y+r*2)], 4, np.pi/4)
    else:
        k = {'gable': 1.9, 'steep': 2.6, 'spire': 3.2}[st]
        m.lathe('house_roof', x, z, [(r*1.35, y), (r*.7, y+r*k*.45), (0, y+r*k)], 16)
    for a in (np.pi/2,):
        for yy in (h*.45, h*.72): window(m, x, yy, z+r*np.sin(a), .6, 1.2, False, 'palace_trim')

def palace(name):
    m = Mesh(); st = STYLE[name]
    m.box('city_paving', 0, -.3, 3, 30, .3, 26)
    for k in range(3): m.box('palace_floor', 0, k*.3, 0, 23-k*.8, .3, 15-k*.8)
    y = .9
    m.box('palace_wall', 0, y, -1, 12, 8, 9)
    for x in (-8, 8):
        m.box('palace_wall', x, y, -1, 4.6, 5.5, 8)
        roof(m, st if st != 'spire' else 'steep', 'palace_wall', x, y+5.5, -1, 4.6, 8)
    for yy in (y+1.2, y+4.8):
        for x in (-4.6, -2.7, 2.7, 4.6): window(m, x, yy, 3.5, 1, 1.9, False, 'palace_trim')
    for x in (-9, -7, 7, 9): window(m, x, y+1.6, 3, .9, 1.8, False, 'palace_trim')
    m.box('palace_trim', 0, y+3.9, -1, 12.2, .35, 9.2)
    door(m, 0, 3.5, 2.4, 3.3, y, 'palace_trim')
    for x in (-2, 2): m.column('palace_wall', 'palace_trim', x, 4.9, y, 3.9, .32)
    m.box('palace_trim', 0, y+3.9, 4.4, 5, .4, 1.6, top='palace_floor')
    roof(m, st, 'palace_wall', 0, y+8, -1, 12, 9)
    for x in (-11, 11): tower(m, st, x, -1, 1.9, 10)
    return m

def rampart(name):
    m = Mesh(); st = STYLE[name]
    for s in (-1, 1):
        m.box('city_rampart', s*8, 0, 0, 10, 6, 2.4, top='city_paving')
        for k in range(7):
            for z in (-1.0, 1.0): m.box('city_rampart', s*(3.7+k*1.45), 6, z, .75, .9, .4)
        tower(m, st, s*14.5, 0, 2.3, 9)
        m.box('city_rampart', s*2.6, 0, 0, 1.6, 7.5, 3.4)
        roof(m, 'tiered' if st == 'tiered' else 'gable' if st != 'dome' else 'dome', 'city_rampart', s*2.6, 7.5, 0, 1.6, 3.4)
    m.box('city_rampart', 0, 5, 0, 3.6, 2, 2.8, top='city_paving')
    m.box('palace_trim', 0, 4.6, 0, 3.6, .4, 3)
    for x in np.linspace(-1.5, 1.5, 7): m.box('house_wood', x, 3.4, 0, .16, 1.2, .16)
    m.box('city_paving', 0, -.15, 0, 3.6, .15, 9)
    return m

GLASS = {'ignivar': (.9, .42, .08), 'frostheim': (.35, .55, .75), 'sylvaris': (.25, .55, .45)}

def write_glb(mesh, texdir, name, path, size=512):
    bin_ = bytearray(); views = []; acc = []; images = []; textures = []; mats = []; prims = []
    def view(b, target=None):
        while len(bin_) % 4: bin_.append(0)
        v = {'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(b)}
        if target: v['target'] = target
        bin_.extend(b); views.append(v); return len(views)-1
    def accessor(a, typ, ct, target, mm=False):
        d = {'bufferView': view(a.tobytes(), target), 'componentType': ct, 'count': len(a), 'type': typ}
        if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        acc.append(d); return len(acc)-1
    def tex(im, q):
        o = io.BytesIO(); im.save(o, 'JPEG', quality=q)
        images.append({'bufferView': view(o.getvalue()), 'mimeType': 'image/jpeg'})
        textures.append({'source': len(images)-1, 'sampler': 0}); return len(textures)-1
    for mat, (P, N, U, I) in mesh.parts.items():
        if mat == 'glass':
            c = GLASS.get(name, (.16, .24, .34))
            md = {'name': mat, 'pbrMetallicRoughness': {'baseColorFactor': [*c, 1], 'metallicFactor': 0, 'roughnessFactor': .15}}
            if name == 'ignivar': md['emissiveFactor'] = [.8, .3, .05]
        else:
            load = lambda k: Image.open(f'{texdir}/{name}/{mat}_{k}.jpg').resize((size, size), Image.LANCZOS)
            r = load('rough').convert('L'); z = Image.new('L', r.size, 0)
            md = {'name': mat, 'normalTexture': {'index': tex(load('normal'), 90)},
                  'pbrMetallicRoughness': {'baseColorTexture': {'index': tex(load('albedo'), 88)},
                                           'metallicRoughnessTexture': {'index': tex(Image.merge('RGB', (z, r, z)), 80)},
                                           'metallicFactor': 0}}
        mats.append(md)
        P = np.array(P, np.float32); N = np.array(N, np.float32)
        prims.append({'attributes': {'POSITION': accessor(P, 'VEC3', 5126, 34962, True), 'NORMAL': accessor(N, 'VEC3', 5126, 34962),
                                     'TEXCOORD_0': accessor(np.array(U, np.float32), 'VEC2', 5126, 34962)},
                      'indices': accessor(np.array(I, np.uint32), 'SCALAR', 5125, 34963), 'material': len(mats)-1})
    j = {'asset': {'version': '2.0', 'generator': 'elarion make_buildings.py'}, 'scene': 0, 'scenes': [{'nodes': [0]}],
         'nodes': [{'mesh': 0, 'name': os.path.basename(path)[:-4]}], 'meshes': [{'primitives': prims}], 'materials': mats,
         'images': images, 'textures': textures, 'samplers': [{'wrapS': 10497, 'wrapT': 10497}],
         'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(bin_)}]}
    js = json.dumps(j, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4); bin_ += b'\0'*(-len(bin_) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(js)+len(bin_)) + struct.pack('<II', len(js), 0x4E4F534A) + js
                           + struct.pack('<II', len(bin_), 0x004E4942) + bin_)
    return sum(len(p[3]) for p in mesh.parts.values())//3

if __name__ == '__main__':
    texdir, out = sys.argv[1], sys.argv[2]
    sys.modules['make_buildings'] = sys.modules[__name__]
    from more_buildings import EXTRA
    kinds = {'house': house, 'temple': temple, 'palace': palace, 'city_wall': rampart, **EXTRA}
    for name in STYLE:
        os.makedirs(f'{out}/{name}', exist_ok=True)
        for kind, f in kinds.items():
            p = f'{out}/{name}/{kind}.glb'
            t = write_glb(f(name), texdir, name, p)
            print(name, kind, t, 'tri', round(os.path.getsize(p)/1e6, 2), 'MB', flush=True)
