#!/usr/bin/env python3
"""Generates every table, picture and tune the demo needs into build/."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build')
rnd = random.Random(7)
out = []                                   # generated ACME source
def bytesrc(name, data):
    data = [int(v) & 255 for v in data]
    out.append(name)
    for i in range(0, len(data), 16):
        out.append('  !byte ' + ','.join(map(str, data[i:i+16])))
def save(name, data): open(f'{B}/{name}', 'wb').write(bytes(data))
LINES = 72                                 # double-height funnel lines, char rows 3-20

# ---------------------------------------------------------------- funnel slices
# Every slice: a lit cylinder, one of 24 widths, 16 rotation phases, 4 sub-byte
# shifts. Eight variants are interleaved so slices match the bitmap's 8-byte stride.
WID = list(range(1, 21)) + [22, 24, 27, 30]
DARK, MID, LIGHT = 2, 3, 1                 # bit pairs (01 counts as background for sprites)
BAY = [[.125, .625, .375, .875], [.75, .25, .95, .5]]
def slice_px(w, ph):
    n = 4*w; px = []; phi = ph/16*2*math.pi
    for x in range(n):
        u = (x+.5)/n*2-1; th = math.asin(u)
        tex = .55*math.cos(4*th-phi) + .3*math.cos(8*th-2*phi+1.3) + .25*math.cos(12*th-3*phi+.4)
        lit = .5+.5*math.cos(th+.75)
        b = -.36 + 1.25*lit + .78*tex      # 0..1 -> dark..light
        d = BAY[ph & 1][(x+(ph >> 1)) & 3]
        v = max(0, min(1.999, b*2)); s = int(v)+(1 if v-int(v) > d else 0)
        edge = min(x, n-1-x)
        if n > 8 and edge < 3 and (edge+1)/4 < BAY[(ph >> 1) & 1][(x*3+ph) & 3]: px.append(0)
        else: px.append((DARK, MID, LIGHT)[min(2, s)])
    return px
regions = [[0x3080, 0x4000, bytearray()], [0x5800, 0x6000, bytearray()], [0x8000, 0xc000, bytearray()]]
blk = [0]*192
for ci, w in sorted(enumerate(WID), key=lambda t: -t[1]):
    for hp in range(8):
        d = bytearray(8*(w+1))
        for p in (0, 1):
            px = slice_px(w, hp*2+p)
            for sh in range(4):
                q = [0]*sh + px + [0]*(4-sh)
                for c in range(w+1):
                    a = q[c*4:c*4+4]
                    d[c*8+p*4+sh] = a[0] << 6 | a[1] << 4 | a[2] << 2 | a[3]
        for r in regions:
            if r[0]+len(r[2])+len(d) <= r[1]:
                blk[ci*8+hp] = r[0]+len(r[2]); r[2] += d; break
        else: raise SystemExit('slice memory full')
for i, r in enumerate(regions): save(f'slices{i}.bin', r[2] or b'\0')
bytesrc('blklo', [a & 255 for a in blk]); bytesrc('blkhi', [a >> 8 for a in blk])
bytesrc('cls8', [i*8 for i in range(24)]); bytesrc('wid', WID)

# ---------------------------------------------------------------- funnel shape
prof = []
for i in range(LINES):
    f = i/(LINES-1)
    w = 3 + 13*(1-f)**1.15 + 14*math.exp(-(i/7.5)**1.2)
    if i > 58: w += (i-58)*.62             # dust skirt
    c = min(range(24), key=lambda k: abs(WID[k]-w))
    prof.append(min(c, 22))
bytesrc('wbase', prof)
bytesrc('twist', [int(i*1.15 + rnd.choice([0, 0, 1, 1, 2, 5]) + 3*math.sin(i*.21)) & 15 for i in range(LINES)])
out.append('!align 255,0')
bytesrc('wob', [1 if math.sin(2*math.pi*i/64)+.6*math.sin(2*math.pi*i*3/128+1)+rnd.uniform(-.35, .35) > .35 else 0 for i in range(256)])
bytesrc('wob2', [1 if math.sin(2*math.pi*i/64) > .35 else 0 for i in range(80)])
A1, A2 = .44*128/2/math.pi, .17*256/2/math.pi
out.append('!align 255,0')
bytesrc('sway1', [round(20-A1*math.cos(2*math.pi*i/128)) for i in range(128+LINES)])
out.append('!align 255,0')
bytesrc('sway2', [round(20-A2*math.cos(2*math.pi*i/256)) for i in range(256+LINES)])
bytesrc('nextl', [32 if i in (30, 31) else i+2 if i < 32 else i+1 for i in range(LINES)])
bytesrc('entry', [(31-w)*8 for w in WID]); bytesrc('hwm1', [2*w-1 for w in WID])
bytesrc('lcol', [x >> 2 for x in range(160)])
bytesrc('llo', [(x >> 2)*8 & 255 for x in range(160)]); bytesrc('lhi', [(x >> 2)*8 >> 8 for x in range(160)])
bytesrc('rowlo', [((3+i//4)*320 + (i % 4)*2) & 255 for i in range(LINES)])
bytesrc('rowhi', [0x60+(((3+i//4)*320 + (i % 4)*2) >> 8) for i in range(LINES)])
bytesrc('rowhib', [0xe0+(((3+i//4)*320 + (i % 4)*2) >> 8) for i in range(LINES)])
bytesrc('c8lo', [(c*8) & 255 for c in range(41)]); bytesrc('c8hi', [(c*8) >> 8 for c in range(41)])

# ---------------------------------------------------------------- still picture
mc = np.zeros((200, 160), int)
scr = np.zeros((25, 40), int); col = np.zeros((25, 40), int)
def cell(r, c, light, dark, mid): scr[r, c] = light << 4 | dark; col[r, c] = mid
for r in range(3, 21):
    k = (12, 0, 11) if r < 5 else (15, 11, 12) if r < 17 else (15, 9, 12) if r < 19 else (12, 9, 8)
    for c in range(40): cell(r, c, *k)
def poly(pts, v):
    im = Image.new('L', (160, 200)); ImageDraw.Draw(im).polygon(pts, fill=1); mc[np.array(im) > 0] = v
def line(pts, v, w=1):
    im = Image.new('L', (160, 200)); ImageDraw.Draw(im).line(pts, fill=1, width=w); mc[np.array(im) > 0] = v
H = 168
for c in list(range(0, 7)) + list(range(33, 40)):
    for r in range(17, 21): cell(r, c, 7, 0, 0)
# barn, silo and house on the left
poly([(4, H), (4, H-15), (7, H-22), (12, H-25), (17, H-22), (20, H-15), (20, H)], DARK)
poly([(22, H), (22, H-25), (24, H-28), (26, H-25), (26, H)], DARK)
mc[H-9:H-4, 8:10] = LIGHT; mc[H-9:H-4, 14:16] = LIGHT
# wind pump, tree and fence on the right
line([(139, H-26), (136, H)], DARK); line([(139, H-26), (142, H)], DARK)
for y in (H-6, H-13, H-19): line([(137, y), (141, y)], DARK)
for a in range(8):
    line([(139, H-26), (139+round(3.6*math.cos(a*math.pi/4)), H-26+round(6*math.sin(a*math.pi/4)))], DARK)
line([(149, H), (148, H-14)], DARK, 2)
for _ in range(60):
    a = rnd.uniform(0, 6.28); q = rnd.random()**.5
    x = 147+6*q*math.cos(a); y = H-19+9*q*math.sin(a)
    mc[int(y):int(y)+3, max(134, int(x)):min(160, int(x)+2)] = DARK
for x in range(143, 160, 4): mc[H-5:H, x] = DARK
mc[H-4, 143:160] = DARK
# ploughed field in perspective
for r in (21, 22):
    for c in range(40): cell(r, c, 8, 9, 5)
for y in range(H, 183):
    z = 18/(y-H+2.2)
    for x in range(160):
        u = (x-79.5)*z/7
        s = math.sin(u*2.2)
        g = (y-H)/16
        d = BAY[y & 1][x & 3]
        mc[y, x] = 0 if s*.5+.5 < .25+.5*d else (DARK if d > g*.75 else MID)
mc[H, :] = DARK
mc[H-0, 40:120:3] = MID
# lightning: exclusive-or lists; the cells they cross get white as colour 01
def bolt(name, x0, lo, hi, seed):
    r = random.Random(seed); im = np.zeros((200, 160), int); x = x0; dirn = 0
    y = 24
    while y < 135:
        if y % 4 == 0: dirn = r.choice([-1, 0, 1])+(.6 if x < lo+3 else -.6 if x > hi-3 else 0)
        x = max(lo, min(hi, x+dirn)); im[y, int(x)] = 1
        if y < 90: im[y, int(x)+1] = 1
        if y in (60, 84):                  # forks
            fx = x
            for k in range(22):
                fx += r.choice([0, 1]) * (1 if y == 60 else -1)
                if lo <= fx <= hi: im[y+k, int(fx)] = 1
        y += 1
    L = []
    for y in range(200):
        for c in range(40):
            a = im[y, c*4:c*4+4]
            if a.any():
                L.append(((y//8)*320+c*8+(y & 7), a[0] << 6 | a[1] << 4 | a[2] << 2 | a[3]))
                scr[y//8, c] = 0x10 | (scr[y//8, c] & 15)
    if len(L) > 255: raise SystemExit('bolt too long')
    bytesrc(name+'lo', [o & 255 for o, _ in L]); bytesrc(name+'hi', [o >> 8 for o, _ in L]); bytesrc(name+'v', [v for _, v in L])
    out.append(f'{name}n = {len(L)}')
bolt('boltr', 149, 144, 154, 5); bolt('boltl', 11, 5, 15, 12)
bm = bytearray(8000)
for y in range(200):
    for c in range(40):
        a = mc[y, c*4:c*4+4]; bm[(y//8)*320+c*8+(y & 7)] = int(a[0] << 6 | a[1] << 4 | a[2] << 2 | a[3])
save('bitmap.bin', bm)

# ---------------------------------------------------------------- storm clouds (120 chars)
yy, xx = np.mgrid[0:24, 0:160]
def puffs(n, y0, y1, r0, r1, low, f):      # lit balls, painted from the back (top) forward
    for cy, cx, R in sorted((rnd.uniform(y0, y1), rnd.uniform(0, 160), rnd.uniform(r0, r1)) for _ in range(n)):
        if cy+R*.8 > low: R = (low-cy)/.8
        if R < 1.5: continue
        dx = ((xx-cx+80) % 160-80)/(R*1.15); dy = (yy-cy)/(R*.8); q = dx*dx+dy*dy
        sh = .55*np.sqrt(np.clip(1-q, 0, 1))-.55*dy-.4*dx
        f = np.where(q < 1, sh, f)
    return f
def dith(f):
    o = np.zeros((24, 160), int)
    for y in range(24):
        for x in range(160):
            v = max(0, min(3, f[y, x])); o[y, x] = int(v)+(1 if v-int(v) > BAY[y & 1][x & 3] else 0)
    return np.minimum(o, 3)
HOLE = -9
# near layer: solid top row, big bright puffs hanging in clumps, open gaps between them
f = puffs(70, -4, 3, 4, 6, 9.5, np.where(yy < 8, 0., HOLE))
for cx, w, dep in ((14, 13, 19), (50, 8, 16), (86, 15, 22), (127, 10, 18)):
    for cy, ox, R in sorted((rnd.uniform(6, dep-3), rnd.uniform(-w*.8, w*.8), rnd.uniform(3.5, 6)) for _ in range(16)):
        ox *= 1-(cy-6)/(dep+4)
        dx = ((xx-cx-ox+80) % 160-80)/(R*1.15); dy = (yy-cy)/(R*.8); q = dx*dx+dy*dy
        f = np.where(q < 1, .55*np.sqrt(np.clip(1-q, 0, 1))-.55*dy-.4*dx, f)
near = np.where(f == HOLE, 0, np.maximum(2, dith(2.05+1.5*f))); near[23] = 0
# far layer: dark bank, only black, blue and a little dark grey
f = puffs(60, 6, 19, 3.5, 6, 22.6, np.full((24, 160), -.35))
far = np.minimum(2, dith(np.where(f == -.35, 0, .5+1.35*f))); far[23] = 0
cs = bytearray(0x800)
def pack(im, y, x0):                       # one byte: four pixels from x0, wrapping
    v = 0
    for i in range(4): v = v << 2 | (0, 3, 1, 2)[im[y, (x0+i) % 160]]
    return v
for r in range(3):
    for c in range(40):
        for y in range(8): cs[(r*40+c)*8+y] = pack(near, r*8+y, c*4)
assert (near[:8] > 0).all()                # row 0 never shows the far layer
fd = bytearray(0xa00)
for s in range(4):
    for r in range(2):
        for c in range(40):
            for y in range(8): fd[s*640+r*320+c*8+y] = pack(far, 8+r*8+y, c*4+s)
holes = [r*40+c for c in range(40) for r in (1, 2) if (near[r*8:r*8+8, c*4:c*4+4] == 0).any()]
holes = [h | (0 if (near[h//40*8:h//40*8+8, h%40*4:h%40*4+4] > 0).any() else 128) for h in holes]
save('far.bin', fd); save('holes.bin', [len(holes)]+holes)
print('cloud chars with gaps', len(holes), 'all gap', sum(h > 127 for h in holes))
save('charset.bin', cs)
for r in range(3):
    for c in range(40): scr[r, c] = r*40+c; col[r, c] = 8+6
fade = [11, 12, 15]
for r in (23, 24):
    for c in range(40): scr[r, c] = 128+32; e = min(c, 39-c); col[r, c] = 0 if e == 0 else fade[e-1] if e < 4 else 1 if r == 23 else 7
save('screen.bin', [int(v) for v in scr.flatten()] ); save('colour.bin', [int(v) for v in col.flatten()])

# ---------------------------------------------------------------- flying things (6 objects x 8 turns)
S = 8
def obj(draw):
    im = Image.new('L', (24*S, 24*S)); d = ImageDraw.Draw(im)
    P = lambda pts, v=255: d.polygon([(x*S, y*S) for x, y in pts], fill=v)
    R = lambda a, b, c, e, v=255: d.rectangle([a*S, b*S, c*S-1, e*S-1], fill=v)
    O = lambda a, b, c, e, v=255: d.ellipse([a*S, b*S, c*S, e*S], fill=v)
    draw(P, R, O); fr = []
    for k in range(8):
        a = np.array(im.rotate(-45*k, Image.BICUBIC).resize((24, 24), Image.BOX))[1:22] > 115
        o = []
        for row in a:
            for b in range(3): o.append(sum(128 >> i for i in range(8) if row[b*8+i]))
        fr += o+[0]
    return fr
def cow(P, R, O):
    R(5, 8, 18, 14); P([(17, 9), (19, 5), (23, 6), (23, 10), (19, 11)]); R(18, 4, 19, 6); R(21, 4, 22, 6)
    for x in (5, 8, 14, 16.5): R(x, 13, x+1.6, 19)
    R(3, 8, 5, 9); R(3, 8, 4, 13); O(7, 8.6, 11, 12.6, 0); O(13, 9, 16, 13, 0); R(20.6, 7, 21.6, 8, 0); R(10.5, 14, 13, 15.5)
def house(P, R, O):
    P([(3, 11), (12, 3), (21, 11)]); R(5, 12, 19, 20); R(16, 4, 18, 9)
    R(7, 14, 10, 17, 0); R(13, 14, 16, 20, 0)
def car(P, R, O):
    P([(2, 14), (2, 10.5), (6, 10), (9, 6), (16, 6), (19, 10), (22, 11), (22, 14)])
    P([(8, 10), (10, 7.3), (12, 7.3), (12, 10)], 0); P([(13, 10), (13, 7.3), (15.5, 7.3), (17.3, 10)], 0)
    O(4, 11.6, 9, 16.6, 0); O(15, 11.6, 20, 16.6, 0); O(5, 12.5, 8.3, 16); O(16, 12.5, 19.3, 16)
def tree(P, R, O):
    R(11, 13, 13, 21); O(5, 3, 14, 12); O(11, 4, 20, 13); O(7, 7, 17, 15); O(9, 6, 12, 9, 0); O(14, 8, 16, 11, 0)
    P([(9, 22), (12, 18), (15, 22)])
def plank(P, R, O): R(4, 10.6, 20, 13.4); R(7, 11.6, 8, 12.6, 0); R(16, 11.6, 17, 12.6, 0)
def bits(P, R, O):
    for x, y, s in ((4, 5, 3), (13, 3, 2), (18, 9, 3), (8, 12, 2), (13, 15, 3), (3, 17, 2), (19, 17, 2), (11, 8, 2)): R(x, y, x+s, y+s-.6)
sp = []
for o in (cow, house, car, tree): sp += obj(o)
for o in (plank, bits): sp += obj(o)[:4*64]   # half a turn is enough for these
logo = np.array(Image.open(os.path.join(B, '../src/logo.png')).convert('L')) > 0   # 192 x 21, eight sprites
for k in range(8):
    for row in logo[:, k*24:k*24+24]:
        for b in range(3): sp.append(sum(128 >> i for i in range(8) if row[b*8+i]))
    sp.append(0)
assert len(sp) == 48*64
# a glint that runs along the logo; indexed by time + sprite
bytesrc('shine', ([8, 10, 7, 1, 1, 7, 10, 8]+[8]*8+[7]*32+[8]*16)*1+[8, 10, 7, 1, 1, 7, 10, 8])
save('sprites.bin', sp)
out.append('!align 255,0')
for n, R in enumerate((44, 62, 84)):       # x orbit, sprite centring included
    bytesrc(f'orb{n}', [round(-R*math.cos(2*math.pi*i/256))+12 for i in range(256)])
bytesrc('orby', [round(8*math.sin(2*math.pi*i/256)) for i in range(256)])
bytesrc('bob', [round(9+9*math.sin(2*math.pi*i/256)) for i in range(256)])

# ---------------------------------------------------------------- raster sky
cols = [0, 6, 4, 8, 7]; cent = [94, 130, 166, 198]
lev = {0: {}, 1: {0: 6, 6: 14, 4: 14, 8: 15, 10: 15, 7: 1}, 2: {0: 14, 6: 15, 4: 1, 8: 1, 10: 1, 7: 1}}
ev = []
for i, c in enumerate(cent):
    a, b = cols[i], cols[i+1]
    pat = [(-5, b), (-2, a), (2, b)]
    for o, v in pat:
        l = c+o
        if ev: l = max(l, ev[-1][0]+3)
        if l & 7 == 3: l += 1              # never on a badline
        ev.append([l, v])
ev.append([218, 0])
assert all(b[0]-a[0] >= 3 for a, b in zip(ev, ev[1:])), ev
bytesrc('skyline', [l for l, _ in ev]+[233])
for k in lev: bytesrc(f'skyc{k}', [lev[k].get(v, v) if i < len(ev)-1 else 0 for i, (_, v) in enumerate(ev)])
out.append(f'NSKY = {len(ev)}')

# ---------------------------------------------------------------- music: 256 steps, D minor
fr = [min(65535, round(440*2**((n-57)/12)*16777216/985248)) for n in range(96)]   # note 57 = A-4
bytesrc('frlo', [f & 255 for f in fr]); bytesrc('frhi', [f >> 8 for f in fr])
N = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=10, c=1)                                  # B = B flat, c = C sharp
chords = [('D', (2, 5, 9)), ('D', (2, 5, 9)), ('B', (10, 14, 17)), ('C', (12, 16, 19)),
          ('D', (2, 5, 9)), ('G', (7, 10, 14)), ('B', (10, 14, 17)), ('A', (9, 13, 16))]
bass, drum, lead = [], [], []
mel = [[(0, 62, 6), (6, 65, 2), (8, 69, 8)], [(0, 67, 3), (3, 65, 3), (6, 64, 2), (8, 62, 8)],
       [(0, 65, 6), (6, 67, 2), (8, 70, 8)], [(0, 67, 6), (6, 64, 2), (8, 60, 4), (12, 64, 4)],
       [(0, 62, 6), (6, 65, 2), (8, 69, 4), (12, 74, 4)], [(0, 74, 3), (3, 72, 3), (6, 70, 2), (8, 67, 8)],
       [(0, 65, 4), (4, 67, 4), (8, 70, 4), (12, 74, 4)], [(0, 73, 8), (8, 69, 4), (12, 64, 4)]]
for bar in range(16):
    root, tri = chords[bar % 8]; b0 = 12+N[root]+(0 if N[root] < 7 else -0)
    for s in range(16):
        bass.append(b0+(12 if s in (3, 6, 11, 14) else 0))
        drum.append(1 if s in (0, 6, 8) or (s == 14 and bar % 4 == 3) else 2 if s in (4, 12) else 0)
        if bar < 8: lead.append(36+tri[[0, 1, 2, 1, 0, 2, 1, 2][s % 8]]+(12 if s % 8 == 5 else 0))
    if bar >= 8:
        L = [0]*16
        for s, n, _ in mel[bar-8]: L[s] = n-12
        lead += L
bytesrc('mbass', bass); bytesrc('mdrum', drum); bytesrc('mlead', lead)
bytesrc('wind', [round(60+38*math.sin(2*math.pi*i/256)+20*math.sin(6*math.pi*i/256+1)) for i in range(256)])
open(f'{B}/tables.a', 'w').write('\n'.join(out)+'\n')
print('slices', [len(r[2]) for r in regions], 'sky', ev)
