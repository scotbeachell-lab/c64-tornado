#!/usr/bin/env python3
"""tools/splitcheck.py [FRAMES] : colours seen per screen line around the ground/scroller split; crops go to build/split.png"""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
n = int(sys.argv[1]) if len(sys.argv) > 1 else 24
def grab(k):
    f = f'build/sc_{k}.png'
    subprocess.run(['x64sc', '-default', '-warp', '-sounddev', 'dummy', '-autostartprgmode', '1', '+autostart-delay-random',
        '-limitcycles', str(14000000+19656*k*3), '-exitscreenshot', f, '-autostart', 'tornado.prg'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    a = np.array(Image.open(f).convert('RGB')); os.remove(f); return a
with ThreadPoolExecutor(6) as p: F = np.array(list(p.map(grab, range(n))))
ref = np.median(F, axis=0).astype(int)
for y in [57, 58, 59, 60]+list(range(214, 226)):                  # image line y = raster line y+16
    d = (F[:, y].astype(int) != ref[y]).any(2); xs = np.where(d.any(0))[0]
    lit = (F[:, y] > 0).any(2).sum(1)
    print(f'raster {y+16}: frames differing {d.any(1).sum():2d}', f'x {xs.min()}-{xs.max()}' if len(xs) else '-', 'lit px', lit.min(), lit.max())
Image.fromarray(np.vstack([f[196:226] for f in F[:8]])).resize((384*4, 30*8*4), 0).save('build/split.png')
