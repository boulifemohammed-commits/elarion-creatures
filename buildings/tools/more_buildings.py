"""Twelve more building types. Imported by make_buildings.py."""
import numpy as np
from make_buildings import Mesh, STYLE, door, window, roof, dome, tower

def walls(m, st, x, z, w, d, floors=1, y=0, windows=True, door_x=0):
    """storeyed block with base, corner posts, windows and door; returns roof height"""
    m.box('temple_floor', x, y, z, w+.35, .35, d+.35); y += .35
    for f in range(floors):
        m.box('house_wall', x, y, z, w, 3, d)
        for sx in (-1, 1):
            for sz in (-1, 1): m.box('house_wood', x+sx*w/2, y, z+sz*d/2, .26, 3, .26)
        m.box('house_wood', x, y+2.85, z, w+.2, .2, d+.2)
        if windows:
            n = max(1, int(w//2.2))
            for k in range(n):
                wx = x-w/2+(k+.5)*w/n
                if f or abs(wx-(x+door_x)) > 1.3: window(m, wx, y+1, z+d/2)
                window(m, wx, y+1, z-d/2)
            for sx in (-1, 1):
                s = x+sx*w/2
                if (s > 0) == (sx > 0): window(m, s, y+1, z, side=True)   # window() takes the face side from x
        if f == 0 and door_x is not None: door(m, x+door_x, z+d/2, 1.2, 2.2, y)
        y += 3
    return y

def inn(n):
    m = Mesh(); st = STYLE[n]
    y = walls(m, st, 0, 0, 10, 7, 2, door_x=-2)
    roof(m, st, 'house_wall', 0, y, 0, 10, 7)
    m.box('house_wood', 0, 3.3, 4.2, 10, .18, 1.5)
    for x in np.linspace(-4.8, 4.8, 5):
        m.box('house_wood', x, .35, 4.8, .18, 3, .18); m.box('house_wood', x, 3.45, 4.85, .1, .9, .1)
    m.box('house_wood', 0, 4.3, 4.85, 9.8, .1, .12)
    m.box('house_wood', 4, 2.3, 5.1, .9, .7, .08)
    return m

def shop(n):
    m = Mesh(); st = STYLE[n]
    y = walls(m, st, 0, 0, 6, 5, 1, door_x=-1.8)
    roof(m, st, 'house_wall', 0, y, 0, 6, 5)
    for k in range(6):
        x0 = -.4+k*.55
        m.poly('house_roof' if k % 2 else 'palace_wall', [(x0,2.75,2.55),(x0+.55,2.75,2.55),(x0+.55,2.25,4.1),(x0,2.25,4.1)], (0,1,0))
        m.poly('house_roof' if k % 2 else 'palace_wall', [(x0,2.75,2.55),(x0+.55,2.75,2.55),(x0+.55,2.25,4.1),(x0,2.25,4.1)], (0,-1,0))
    for x in (-.3, 2.8): m.box('house_wood', x, 0, 4.0, .14, 2.3, .14)
    m.box('house_wood', 1.25, 0, 3.4, 2.9, 1.0, .8)
    for x in (.3, 1.2, 2.1): m.lathe('palace_trim', x, 3.4, [(.22,1.0),(.3,1.2),(.12,1.45),(0,1.45)], 10)
    return m

def blacksmith(n):
    m = Mesh(); st = STYLE[n]
    y = walls(m, st, -2.5, 0, 5, 5, 1, door_x=0); roof(m, st, 'house_wall', -2.5, y, 0, 5, 5)
    m.box('city_paving', 2.6, 0, 0, 5, .2, 5)
    for x in (.5, 4.8):
        for z in (-2.2, 2.2): m.box('house_wood', x, .2, z, .3, 3, .3)
    m.box('house_wood', 2.65, 3.2, 0, 4.9, .25, 5)
    m.poly('house_roof', [(.2,3.45,-2.9),(5.3,3.45,-2.9),(5.3,4.1,2.9),(.2,4.1,2.9)], (0,1,0))
    m.poly('house_roof', [(.2,3.45,-2.9),(5.3,3.45,-2.9),(5.3,4.1,2.9),(.2,4.1,2.9)], (0,-1,0))
    m.box('temple_wall', 3.8, .2, -1.4, 1.6, 1.1, 1.4); m.box('glass', 3.8, .55, -.68, .7, .45, .05)
    m.box('temple_wall', 3.8, 1.3, -1.6, .7, 4, .7)
    m.box('house_wood', 1.8, .2, .8, .6, .55, .6); m.box('city_rampart', 1.8, .75, .8, 1.1, .28, .4)
    return m

def barracks(n):
    m = Mesh(); st = STYLE[n]
    y = walls(m, st, 0, 0, 16, 6, 1, door_x=0); roof(m, 'gable' if st in ('dome','spire') else st, 'house_wall', 0, y, 0, 16, 6)
    for x in (-6.5, 6.5): m.box('house_wood', x, 0, 4.6, 2, .15, .5); 
    for x in np.linspace(-7, -5.6, 5): m.box('house_wood', x, 0, 4.6, .07, 2, .07)
    for x in (-2.4, 2.4):
        m.box('house_wood', x, 0, 3.8, .14, 4.2, .14); m.box('house_roof', x+.55, 3.1, 3.8, .9, 1.1, .05)
    return m

def library(n):
    m = Mesh(); st = STYLE[n]
    for k in range(3): m.box('temple_floor', 0, k*.3, 0, 16-k*.8, .3, 12-k*.8)
    m.box('temple_wall', 0, .9, -1, 13, 7, 8)
    for x in np.linspace(-5.6, 5.6, 6): m.column('palace_wall', 'palace_trim', x, 4, .9, 6, .36)
    door(m, 0, 3, 2.2, 3.4, .9, 'palace_trim')
    for x in (-4.5, -2.5, 2.5, 4.5): window(m, x, 2.5, 3, .9, 3.2, False, 'palace_trim')
    m.box('palace_trim', 0, 6.9, .8, 14.4, 1, 8.4, top='palace_floor')
    roof(m, st if st in ('dome','spire') else 'gable', 'temple_wall', 0, 7.9, -.2, 12, 8)
    return m

def watchtower(n):
    m = Mesh(); st = STYLE[n]
    tower(m, st, 0, 0, 2.4, 13); door(m, 0, 2.55, 1.2, 2.2, 0, 'palace_trim')
    m.box('temple_floor', 0, 0, 3, 2.4, .2, 1)
    for a in np.linspace(0, 2*np.pi, 12, endpoint=False):
        m.box('house_wood', 2.95*np.cos(a), 8.4, 2.95*np.sin(a), .14, 1.1, .14)
    m.lathe('house_wood', 0, 0, [(2.2, 8.0), (3.1, 8.4)], 24); m.lathe('house_wood', 0, 0, [(3.1, 8.4), (2.3, 8.45)], 24)
    return m

def windmill(n):
    m = Mesh(); st = STYLE[n]
    m.lathe('temple_wall', 0, 0, [(3.4,0),(3.2,1.2)], 14); m.lathe('house_wall', 0, 0, [(3.2,1.2),(2.3,9)], 14)
    k = 'dome' if st == 'dome' else 'cone'
    if k == 'dome': dome(m, 'house_roof', 'palace_trim', 0, 0, 9, 2.4)
    else: m.lathe('house_roof', 0, 0, [(2.8,8.9),(1.4,10.6),(0,12)], 14)
    door(m, 0, 3.3, 1.2, 2.2, 0); window(m, 0, 4.5, 2.8)
    m.box('house_wood', 0, 7.8, 3.0, .5, .5, 1.4)
    hub = np.array((0, 8.05, 3.75))
    for i in range(4):
        a = np.pi/4 + i*np.pi/2; u = np.array((np.cos(a), np.sin(a), 0)); v = np.array((-np.sin(a), np.cos(a), 0))
        for mat, r0, r1, a0, a1, dz in (('house_wood', 0, 6, -.1, .1, .05), ('palace_wall', 1.2, 5.8, .1, 1.3, 0)):
            q = [hub+u*r+v*s+(0,0,dz) for r, s in ((r0,a0),(r1,a0),(r1,a1),(r0,a1))]
            m.poly(mat, q, (0,0,1)); m.poly(mat, q, (0,0,-1))
    return m

def well(n):
    m = Mesh(); st = STYLE[n]
    m.lathe('city_paving', 0, 0, [(2.2,0),(2.2,.15)], 16); m.lathe('city_paving', 0, 0, [(2.2,.15),(1.3,.16)], 16)
    for prof in ([(1.3,0),(1.3,1.1)], [(1.3,1.1),(.95,1.1)], [(.95,1.1),(.95,.2)]):
        m.lathe('temple_wall', 0, 0, prof, 16)
    m.lathe('glass', 0, 0, [(.96,.5),(0,.5)], 16)
    for x in (-1.15, 1.15): m.box('house_wood', x, 1.1, 0, .18, 2, .18)
    m.box('house_wood', 0, 2.6, 0, 2.5, .14, .14); m.box('house_wood', 0, 1.6, 0, .4, .45, .4)
    m.box('house_wood', 0, 2.05, 0, .05, .55, .05)
    m.gable('house_roof', 'house_wood', 0, 3.1, 0, 2.6, .9, 1.8, .25)
    return m

def market_stall(n):
    m = Mesh(); st = STYLE[n]
    m.box('city_paving', 0, 0, 0, 5, .15, 4)
    for x in (-1.9, 1.9):
        for z in (-1.2, 1.2): m.box('house_wood', x, .15, z, .14, 2.4 if z > 0 else 2.9, .14)
    for k in range(8):
        x0 = -2.2+k*.55; mat = 'house_roof' if k % 2 else 'palace_wall'
        q = [(x0,3.15,-1.5),(x0+.55,3.15,-1.5),(x0+.55,2.45,1.7),(x0,2.45,1.7)]
        m.poly(mat, q, (0,1,0)); m.poly(mat, q, (0,-1,0))
    m.box('house_wood', 0, .15, .8, 3.7, .95, .8)
    for i, x in enumerate(np.linspace(-1.5, 1.5, 5)):
        m.lathe(('palace_trim','house_roof')[i % 2], x, .8, [(.22,1.1),(.28,1.3),(0,1.5)], 10)
    for x, z in ((2.6,.6),(2.6,-.3),(-2.6,0)): m.lathe('house_wood', x, z, [(.32,.15),(.42,.6),(.32,1.0),(0,1.0)], 12)
    return m

def bridge(n):
    m = Mesh(); st = STYLE[n]
    L, W, seg = 18, 4, 18
    deck = lambda x: 1.2+2.2*np.cos(np.pi*x/L)**2
    under = lambda x: max(0, 2.9*(1-(x/5.5)**2)) if abs(x) < 5.5 else 0
    xs = np.linspace(-L/2, L/2, seg+1)
    for a, b in zip(xs, xs[1:]):
        m.poly('city_paving', [(a,deck(a),-W/2),(b,deck(b),-W/2),(b,deck(b),W/2),(a,deck(a),W/2)], (0,1,0))
        m.poly('city_rampart', [(a,under(a),-W/2),(b,under(b),-W/2),(b,under(b),W/2),(a,under(a),W/2)], (0,-1,0))
        for z, s in ((-W/2,-1),(W/2,1)):
            m.poly('city_rampart', [(a,under(a),z),(b,under(b),z),(b,deck(b),z),(a,deck(a),z)], (0,0,s))
            for zz, o in ((z, s), (z-s*.3, -s)):
                m.poly('temple_wall', [(a,deck(a),zz),(b,deck(b),zz),(b,deck(b)+.8,zz),(a,deck(a)+.8,zz)], (0,0,o))
            m.poly('palace_trim', [(a,deck(a)+.8,z),(b,deck(b)+.8,z),(b,deck(b)+.8,z-s*.3),(a,deck(a)+.8,z-s*.3)], (0,1,0))
    for x in (-L/2, L/2):
        for z in (-W/2+.15, W/2-.15):
            m.box('temple_wall', x, 0, z, .6, deck(x)+1.3, .6)
    return m

def shrine(n):
    m = Mesh(); st = STYLE[n]
    for k in range(3): m.box('temple_floor', 0, k*.25, 0, 6-k*.7, .25, 6-k*.7)
    for x in (-1.8, 1.8):
        for z in (-1.8, 1.8): m.column('palace_wall', 'palace_trim', x, z, .75, 3.2, .26)
    m.box('palace_trim', 0, 3.95, 0, 4.8, .45, 4.8)
    roof(m, st, 'temple_wall', 0, 4.4, 0, 4.4, 4.4)
    m.box('temple_wall', 0, .75, 0, 1.1, .9, 1.1)
    m.lathe('palace_trim', 0, 0, [(0,1.65),(.4,2.1),(0,2.75)], 6)
    return m

def monument(n):
    m = Mesh(); st = STYLE[n]
    m.lathe('city_paving', 0, 0, [(6,0),(6,.2)], 24); m.lathe('city_paving', 0, 0, [(6,.2),(4,.21)], 24)
    for prof in ([(4,0),(4,.9)], [(4,.9),(3.5,.9)], [(3.5,.9),(3.5,.3)]): m.lathe('palace_wall', 0, 0, prof, 24)
    m.lathe('glass', 0, 0, [(3.52,.65),(0,.65)], 24)
    m.box('temple_wall', 0, .3, 0, 2, 2, 2); m.box('palace_trim', 0, 2.3, 0, 2.3, .3, 2.3)
    m.lathe('palace_wall', 0, 0, [(.95,2.6),(.55,9.5),(0,10.6)], 4, np.pi/4)
    m.lathe('palace_trim', 0, 0, [(0,10.8),(.5,11.3),(0,12)], 8)
    return m

EXTRA = {'inn': inn, 'shop': shop, 'blacksmith': blacksmith, 'barracks': barracks, 'library': library,
         'watchtower': watchtower, 'windmill': windmill, 'well': well, 'market_stall': market_stall,
         'bridge': bridge, 'shrine': shrine, 'monument': monument}
