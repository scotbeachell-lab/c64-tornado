#!/usr/bin/env python3
"""YouTube video and Short about TORNADO. Rebuild steps: youtube.md.
make.py WORK sync | still long|short SEC... | long | short       WORK holds capture.py's output and sid.wav"""
import math, os, re, subprocess, sys, wave
from multiprocessing import get_context
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); P = HERE+'/..'; T = os.path.abspath(sys.argv[1])
FPS, LOOP, RATE = 50, 1536, 48000          # one tune loop is 1536 frames
REAL = 985248/19656                        # PAL frame rate; shown at 50, so sound is slowed 0.25 % to match
PAL = np.fromfile(T+'/pal.bin', np.uint8).reshape(-1, 3)
RAW = np.memmap(T+'/frames.raw', np.uint8, 'r').reshape(-1, 272, 384)
STATE = np.fromfile(T+'/state.raw', np.uint8).reshape(-1, 18).astype(int)
# ---------------------------------------------------------------- the demo's own data
prg = open(P+'/build/raw.prg', 'rb').read(); MEM = bytearray(65536); MEM[0x801:0x801+len(prg)-2] = prg[2:]
SRC = open(P+'/build/tables.a').read()
def tab(n): return [int(x) for x in re.findall(r'\d+', re.search(r'^'+n+r'\n((?:  !byte .*\n)+)', SRC, re.M)[1])]
BLK = [l+h*256 for l, h in zip(tab('blklo'), tab('blkhi'))]; WID, TWIST, SW1, SW2 = tab('wid'), tab('twist'), tab('sway1'), tab('sway2')
SKYL, SKYC = tab('skyline'), tab('skyc0')
def pairs(bs): return [b >> s & 3 for b in bs for s in (6, 4, 2, 0)]
CHAR = np.fromfile(os.path.expanduser('~/.local/share/vice/C64/chargen-901225-01.bin'), np.uint8).reshape(-1, 8)[256:512]   # lower/upper set
BITS = np.unpackbits(CHAR[:, :, None], axis=2).astype(bool)
def glyphs(s):
    c = [ord(ch)-96 if 'a' <= ch <= 'z' else ord(ch) for ch in s]
    return np.concatenate([BITS[i] for i in c], 1)
def text(img, s, x, y, kx, ky, top=1, bot=7, shadow=True, centre=False, pop=1.):
    if not s: return
    m = glyphs(s).repeat(ky, 0).repeat(kx, 1); c = np.empty(m.shape+(3,), np.uint8); h = m.shape[0]//2; c[:h] = PAL[top]; c[h:] = PAL[bot]
    a, c = Image.fromarray(m), Image.fromarray(c)
    if pop != 1: z = (round(a.width*pop), round(a.height*pop)); a, c = a.resize(z, 0), c.resize(z, 0)
    if centre: x -= a.width//2; y -= a.height//2
    if shadow: img.paste((0, 0, 0), (x+kx, y+kx), a)
    img.paste(c, (x, y), a)
ease = lambda u: (lambda v: v*v*(3-2*v))(min(1, max(0, u)))
def ambient(g, W, H, k=.33):
    a = Image.fromarray(g[36:235, 40:344]).resize((W//20, H//20), Image.BILINEAR).filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BICUBIC)
    return Image.fromarray((np.asarray(a, np.float32)*k).astype(np.uint8))

# ---------------------------------------------------------------- 16:9 video
PANELS = [
 (0, 384, 'TORNADO', ['A demo for the', 'Commodore 64', '', '1982 hardware', '1 MHz, 64 KB', '', 'vibed by', 'LunarjetmaN'], None),
 (1536, 384, 'THE FUNNEL', ['72 slices of a lit', 'spinning cylinder.', 'The CPU copies the', 'right one per line.', 'No sprites in it.'], 'funnel'),
 (1920, 384, 'THE SWAY', ['Two waves run', 'along the funnel', 'and add up, like a', 'rope hanging from', 'the cloud.'], 'sway'),
 (2304, 384, 'THE CLOUDS', ['The video chip can', 'scroll one layer.', 'The CPU blends a', 'slower one into', 'the gaps.'], 'clouds'),
 (2688, 384, 'THE SKY', ['Just 1 background', 'colour, changed', '%d times while the' % (len(SKYC)), 'beam draws the', 'picture.'], 'sky'),
 (3072, 384, 'THE DEBRIS', ['8 sprites orbit in', 'front of and', 'behind the funnel,', 'tumbling as they', 'go.'], 'debris'),
 (3456, 384, 'THE BORDER', ['Off limits, unless', 'one bit flips at', 'the right line.', 'The same 8 sprites', 'draw the logo.'], 'border'),
 (3840, 384, 'THE SOUND', ['1 SID chip: drums', 'and bass, a lead,', 'and filtered noise', 'for the wind and', 'the thunder.'], 'sound'),
 (4224, 384, 'THE BUDGET', ['25 pictures a', 'second, 96% of', 'them on time.', '%d KB on disk, and' % round(os.path.getsize(P+'/tornado.prg')/1000), 'RAM nearly full:'], 'memory'),
 (5760, 384, 'THANKS', ['for watching!', '', '6502 assembly', 'and Python tools', 'Code written with', 'Claude', '', 'Recorded in VICE,', 'not yet tried on a', 'real C64'], None)]
END = 6144
def big(a, k, l=None):                     # palette index array -> scaled picture
    return Image.fromarray(PAL[np.asarray(a)]).resize((len(a[0])*k, len(a)*(l or k)), 0)
def art(kind, img, x, y, n):               # 440 x 380 illustration made from the demo's data
    d = ImageDraw.Draw(img); f = n//2; c3 = [0, 15, 11, 12]
    if kind == 'funnel':
        rows = []
        for i in range(42):
            ci = 11+(1 if math.sin(i*.2+f*.12) > .4 else 0); w = WID[ci]; ph = (TWIST[i]+2*(f//2)) & 15; a = BLK[ci*8+(ph >> 1)]+(ph & 1)*4+(3 if ci == 11 else 1)
            r = [c3[v] for v in pairs(MEM[a+c*8] for c in range(w+1))]; rows.append(([0]*(0 if ci > 11 else 0)+r+[0]*8)[:55])
        img.paste(big(rows, 8, 9), (x, y))
    elif kind == 'sway':
        q1, q2 = f % 128, -f % 256; an = -SW1[q1]-SW2[q2]
        for name, cx, col, fn in (('wave 1', 70, 14, lambda i: SW1[q1+i]-20), ('wave 2', 190, 10, lambda i: SW2[q2+i]-20), ('sum', 335, 7, lambda i: SW1[q1+i]+SW2[q2+i]+an)):
            pts = [(x+cx+4*fn(i), y+40+i*4.6) for i in range(72)]
            d.line([(x+cx, y+40), (x+cx, y+370)], fill=tuple(PAL[11]), width=2); d.line(pts, fill=tuple(PAL[col]), width=8, joint='curve')
            text(img, name, x+cx-len(name)*8, y, 2, 3, col, col)
    elif kind == 'clouds':
        cs = open(P+'/build/charset.bin', 'rb').read(); fd = MEM[0xc400:0xc400+640]
        near = np.array([pairs(cs[(r//8*40+c)*8+r % 8] for c in range(40)) for r in range(23)])
        far = np.zeros_like(near); far[8:] = [pairs(fd[r//8*320+c*8+r % 8] for c in range(40)) for r in range(15)]
        pal = np.array([0, 11, 12, 6]); a = np.roll(near, -int(n*.1875*1.5), 1); b = np.roll(far, -int(n*.104*1.5), 1)
        for k, (name, im) in enumerate((('near: hardware', a), ('far: CPU', b), ('together', np.where(a, a, b)))):
            text(img, name, x, y+k*128, 2, 3, 15, 15); img.paste(big(pal[im[:, :73]], 6, 4), (x, y+k*128+28))
    elif kind == 'sky':
        ev = [(74, 0)]+list(zip(SKYL, SKYC)); beam = 74+(n*1.0 % 150)
        for i, (l, c) in enumerate(ev):
            e = ev[i+1][0] if i+1 < len(ev) else 224
            if l < beam: d.rectangle([x, y+(l-74)*2.5, x+300, y+(min(e, beam)-74)*2.5-1], fill=tuple(PAL[c]))
            cur = c if l <= beam else cur
        yb = y+(beam-74)*2.5; d.rectangle([x, yb-2, x+318, yb+2], fill=(255, 255, 255))
        text(img, 'line', x+340, y+110, 2, 4, 15, 15); text(img, '%d' % beam, x+340, y+145, 4, 5); text(img, 'colour', x+340, y+215, 2, 4, 15, 15); text(img, '%d' % cur, x+340, y+250, 4, 5)
    elif kind == 'debris':
        for k, (o, m, col, s) in enumerate(((0, 8, 1, 1), (8, 8, 2, -1), (16, 8, 14, 1), (24, 8, 5, -1), (32, 4, 8, 1), (36, 4, 7, -1))):
            a = 0x4400+(o+(s*(n//8)) % m)*64; im = np.unpackbits(np.frombuffer(bytes(MEM[a:a+63]), np.uint8)).reshape(21, 24)*col
            img.paste(big(im, 5), (x+k % 3*155, y+20+k//3*170))
    elif kind == 'border':
        op = n % 192 >= 80; lg = np.array(Image.open(P+'/src/logo.png').convert('L')) > 0
        d.rectangle([x, y, x+440, y+300], fill=tuple(PAL[0]), outline=tuple(PAL[11]), width=3)
        g = PAL[RAW[1900+n][36:235, 40:344]]; img.paste(Image.fromarray(g).resize((384, 200), Image.BOX), (x+28, y+14))
        if op: img.paste(big(lg[:, :]*7, 2), (x+28, y+232))
        else: d.rectangle([x+3, y+216, x+437, y+297], fill=tuple(PAL[11])); text(img, 'closed', x+220, y+256, 3, 4, 15, 15, centre=True)
        text(img, 'line 249: 24 rows', x, y+314, 3, 3, 1 if op else 11, 1 if op else 11); text(img, 'line 252: 25 rows', x, y+346, 3, 3, 1 if op else 11, 1 if op else 11)
    elif kind == 'sound':
        a = AUD[int((3840+n)/FPS*RATE):][:RATE//20]; k = 480; z = np.flatnonzero((a[:-k-1] < 0) & (a[1:-k] >= 0)); s = z[np.argmax([a[i:i+60].sum() for i in z])] if len(z) else 0
        w = np.interp(np.linspace(0, k-1, 440), np.arange(k), a[s:s+k]) if len(a) >= s+k else np.zeros(440)
        d.rectangle([x, y, x+440, y+330], fill=tuple(PAL[0]), outline=tuple(PAL[11]), width=3)
        for i in range(1, 8): d.line([x+i*55, y+4, x+i*55, y+326], fill=(28, 28, 28))
        d.line([(x+i, y+165-max(-150, min(150, v*330))) for i, v in enumerate(w)], fill=tuple(PAL[5]), width=5, joint='curve')
    elif kind == 'memory':
        use = [(0x0801, 0x3080, 14, 'code, tables'), (0x3080, 0x4000, 12, 'funnel slices'), (0x4000, 0x4400, 7, 'screens'), (0x4400, 0x5000, 10, 'sprites'), (0x5000, 0x5800, 5, 'letters, clouds'), (0x5800, 0x6000, 12, ''),
               (0x6000, 0x8000, 7, ''), (0x8000, 0xc000, 12, ''), (0xc000, 0xc400, 7, ''), (0xc400, 0xd000, 5, ''), (0xd000, 0xdc00, 10, ''), (0xe000, 0xff40, 7, '')]
        for k in range(64):
            c = next((u[2] for u in use if u[0] <= k*1024+512 < u[1]), 11 if k else 14); X, Y = x+k % 16*27, y+k//16*42
            if n > 25+k: d.rectangle([X, Y, X+23, Y+38], fill=tuple(PAL[c]))
            else: d.rectangle([X, Y, X+23, Y+38], outline=tuple(PAL[11]))
        for i, u in enumerate([u for u in use if u[3]]): d.rectangle([x, y+184+i*36, x+22, y+184+i*36+22], fill=tuple(PAL[u[2]])); text(img, u[3], x+36, y+182+i*36, 3, 3, 15, 15)
def long(n):
    W, H = 1920, 1080; g = PAL[RAW[n]]; img = ambient(g, W, H); s = 0.; cur = None
    for p in PANELS:                       # adjoining panels swap text without the screen moving back
        a, b = p[0], p[0]+p[1]
        if a <= n < b: cur = p
        s = max(s, min(1 if a == 0 else ease((n-a+25)/25), 1 if b == END else ease((b+25-n)/25)) if a-25 <= n < b+25 else 0)
    im = Image.fromarray(g[1:271]).resize((1536, 1080), 0).resize((1438, 1080), Image.BOX); img.paste(im, (round(241*(1-s)), 0))
    if s > 0:
        if cur is None: cur = min(PANELS, key=lambda p: min(abs(p[0]-n), abs(p[0]+p[1]-n)))
        x = round(1438+(1-s)*482); d = ImageDraw.Draw(img); d.rectangle([x, 0, 1920, 1080], fill=(10, 9, 18)); d.rectangle([x, 0, x+5, 1080], fill=tuple(PAL[4]))
        k = n-cur[0]; pn = Image.new('RGB', (482, 1080), (10, 9, 18)); text(pn, cur[2], 22, 60, 5 if len(cur[2]) < 8 else 5 if len(cur[2]) <= 11 else 4, 9)
        for i, l in enumerate(cur[3]): text(pn, l, 22, 180+i*50, 3, 4, 1, 15)
        if cur[4]: art(cur[4], pn, 22, 560, max(0, min(383, k)))
        o = ease(min(k+1, cur[1]-k)/10) if cur[0] and cur[0]+cur[1] != END else 1
        img.paste(Image.blend(Image.new('RGB', pn.size, (10, 9, 18)), pn, max(0, min(1, o))).crop((8, 0, 482, 1080)), (x+8, 0))
    if n > END-60: img = Image.blend(img, Image.new('RGB', img.size), min(1, (n-END+60)/55))
    return img

# ---------------------------------------------------------------- Short
START = 3840; SLOT = 192
CAPS = [('THIS RUNS ON A', 'COMMODORE 64'), ('THAT IS 1 MHZ', 'AND NO GPU'), ('THE TWISTER IS', 'ALL CPU'), ('AND YES THAT IS', 'A FLYING COW'),
        ('ONLY 16 COLOURS', 'EVER MADE'), ('A LOGO IN THE', 'BORDER'), ('3 VOICES FROM', '1 SID CHIP'), ('ALL OF IT IN', '%d KB' % round(os.path.getsize(P+'/tornado.prg')/1000))]
CAPS[4] = ('THE WHOLE MACHINE', 'HAS 16 COLOURS')
VIEW = {3: 'cow', 5: 'logo'}
def smooth(v, k): w = np.hanning(2*k+1); return np.convolve(np.pad(v, k, 'edge'), w/w.sum(), 'valid')
COWX = smooth(STATE[:, 0].astype(float)+256*(STATE[:, 16] & 1)+20, 12); COWY = smooth(STATE[:, 1].astype(float)-5, 12)
def short(m):
    W, H = 1080, 1920; n = START+m; g = PAL[RAW[n]]; img = ambient(g, W, H, .4); i = m//SLOT; f = m % SLOT
    cw, ch, cx, cy = 240., 244., 192., 150.; z = VIEW.get(i)
    if z:
        u = ease(f/22)*ease((SLOT-f)/22); tw = 130. if z == 'cow' else 210.; th = tw*244/240
        tx, ty = (COWX[n], COWY[n]) if z == 'cow' else (192., 272-th/2); cw += (tw-cw)*u; ch += (th-ch)*u; cx += (tx-cx)*u; cy += (ty-cy)*u
    cx = min(352-cw/2, max(32+cw/2, cx)); cy = min(272-ch/2, max(28+ch/2, cy)); h = 1172; y = 430
    im = Image.fromarray(g).resize((384*5, 272*5), 0).resize((W, h), Image.BILINEAR if z else Image.BOX, box=((cx-cw/2)*5, (cy-ch/2)*5, (cx+cw/2)*5, (cy+ch/2)*5))
    d = ImageDraw.Draw(img); d.rectangle([0, y-10, W, y+h+9], fill=tuple(PAL[4])); img.paste(im, (0, y))
    pop = lambda s: 1. if s > 10 else max(.05, 1+.18*math.sin(s/10*math.pi)-(1-s/10)**2)
    a, b = CAPS[i]; ka = min(7, 1010//(8*len(a))); kb = min(11, 1010//(8*len(b)))
    text(img, a, W//2, 165, ka, ka+2, 15, 15, centre=True, pop=1. if i == 0 else pop(f))
    if i == 0 or f >= 24: text(img, b, W//2, 310, kb, kb+5, 1, 7, centre=True, pop=1. if i == 0 else pop(f-24))
    return img

# ---------------------------------------------------------------- sound
def load():
    b = open(T+'/sid.wav', 'rb').read(); ch = int.from_bytes(b[22:24], 'little'); assert int.from_bytes(b[24:28], 'little') == RATE
    return np.frombuffer(b[44:44+(len(b)-44)//2*2], '<i2').astype(np.float32)[::ch]/32768
def sync(x):                               # find frame 0 by matching the drum pattern to noise bursts
    h = 48; e = np.abs(np.diff(x, 2)); e = np.add.reduceat(e, np.arange(0, len(e)-h, h)); on = np.maximum(0, e[8:]-np.maximum(e[4:-4], e[:-8])); on = np.minimum(on, np.percentile(on, 99.5))
    first = np.flatnonzero(abs(x) > .01)[0]//h; dr = tab('mdrum'); best = []
    t = np.array([s*6+k*LOOP for k in range(3) for s in range(256) if dr[s]])*1000/REAL
    for o in range(first-100, first+900): best.append((on[(o+t).astype(int)].sum()+on[(o+t).astype(int)+1].sum(), o))
    best.sort(reverse=True); return (best[0][1]+8)/1000, first/1000, best[0][0]/np.median([b for b, _ in best]), best[:4]
AUD = None
def track():
    global AUD; x = load(); o = sync(x)[0]; n = END*RATE//FPS; AUD = np.interp((o+np.arange(n)/RATE*FPS/REAL)*RATE, np.arange(len(x)), x); AUD -= AUD.mean()
def write(y, out):
    n = len(y); fq = np.fft.rfftfreq(n, 1/RATE); z = np.exp(-2j*np.pi*fq/RATE); y = np.fft.irfft(np.fft.rfft(y)*(fq > 25), n)
    K = (1.53512485958697-2.69169618940638*z+1.19839281085285*z*z)/(1-1.69065929318241*z+.73248077421585*z*z)*(1-2*z+z*z)/(1-1.99004745483398*z+.99007225036621*z*z)
    def lufs(y):
        w = np.fft.irfft(np.fft.rfft(y)*K, n)**2; h = RATE//10; c = np.add.reduceat(w, np.arange(0, n-h, h))/h; b = np.convolve(c, np.ones(4)/4, 'valid')*2
        l = lambda p: -.691+10*np.log10(p+1e-12); b = b[l(b) > -70]; return l(b[l(b) > l(b.mean())-10].mean())
    lim = lambda y: np.where(abs(y) > .7, np.sign(y)*(.7+.19*np.tanh((abs(y)-.7)/.19)), y)
    for _ in range(4): y = y*10**((-14-lufs(lim(y)))/20)
    y = lim(y); y[:144] *= np.linspace(0, 1, 144); y[-144:] *= np.linspace(1, 0, 144)
    print('%.1f LUFS, peak %.2f, %.2f s' % (lufs(y), abs(y).max(), n/RATE))
    with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE); w.writeframes((np.repeat(y[:, None], 2, 1)*32767).astype('<i2').tobytes())
def encode(job):
    kind, a, b = job; W, H = (1920, 1080) if kind == 'long' else (1080, 1920); q = f'{T}/seg_{kind}_{a:05d}.mp4'
    g = subprocess.Popen(['gst-launch-1.0', '-q', 'fdsrc', 'fd=0', f'blocksize={W*H*3}', '!', 'rawvideoparse', f'width={W}', f'height={H}', 'format=rgb', f'framerate={FPS}/1', '!', 'videoconvert', '!', 'video/x-raw,format=I420,colorimetry=bt709', '!',
      'x264enc', 'pass=quant', 'quantizer=16', 'speed-preset=faster', 'bframes=0', 'key-int-max=100', 'threads=1', '!', 'video/x-h264,profile=high', '!', 'h264parse', '!', 'mp4mux', '!', 'filesink', 'location='+q], stdin=subprocess.PIPE)
    for n in range(a, b): g.stdin.write((long if kind == 'long' else short)(n).tobytes())
    g.stdin.close()
    if g.wait(): raise RuntimeError(q)
    return q
def render(kind):
    N = END if kind == 'long' else LOOP; y = AUD.copy() if kind == 'long' else AUD[START*RATE//FPS:(START+LOOP)*RATE//FPS].copy()
    if kind == 'long': k = RATE*3//2; y[-k:] *= np.linspace(1, 0, k)
    write(y, f'{T}/{kind}.wav'); out = f'{HERE}/out/tornado_{"video" if kind == "long" else "short"}.mp4'; os.makedirs(HERE+'/out', exist_ok=True)
    with get_context('fork').Pool(6) as p: segs = p.map(encode, [(kind, a, min(N, a+100)) for a in range(0, N, 100)], chunksize=1)
    c = ['gst-launch-1.0', '-q', 'concat', 'name=c', '!', 'h264parse', '!', 'queue', '!', 'mp4mux', 'name=m', 'faststart=true', '!', 'filesink', 'location='+out]
    for q in segs: c += ['filesrc', 'location='+q, '!', 'qtdemux', '!', 'h264parse', '!', 'queue', '!', 'c.']
    subprocess.run(c+['filesrc', f'location={T}/{kind}.wav', '!', 'wavparse', '!', 'audioconvert', '!', 'avenc_aac', 'bitrate=256000', '!', 'aacparse', '!', 'queue', '!', 'm.'], check=True)
    for q in segs: os.remove(q)
    print(N, 'frames', out, os.path.getsize(out)//1000000, 'MB')
if __name__ == '__main__':
    mode = sys.argv[2]
    if mode == 'sync':
        print(sync(load())); f = STATE[:, 17] > 0; print('flashes start at', [int(i) for i in np.flatnonzero(f[1:] & ~f[:-1])+1], 'frames', len(RAW))
    elif mode == 'thumb':                  # make.py WORK thumb FRAME
        g = PAL[RAW[int(sys.argv[3])]]; im = Image.fromarray(g[52:219, 40:344]).resize((304*5, 167*5), 0).resize((1280, 720), Image.BOX)
        text(im, 'COMMODORE 64', 640, 62, 12, 11, 1, 7, centre=True)
        text(im, '1 MHZ', 215, 420, 9, 14, 1, 7, centre=True); text(im, '15 KB', 1065, 420, 9, 14, 1, 7, centre=True); im.save(HERE+'/out/thumbnail.png')
    else:
        track()
        if mode == 'still':
            for s in sys.argv[4:]: (long if sys.argv[3] == 'long' else short)(int(float(s)*FPS)).save(f'{T}/still_{sys.argv[3]}_{s}.png')
        else: render(mode)
