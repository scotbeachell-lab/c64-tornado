#!/usr/bin/env python3
"""60 frames over 60 s of the show: is the logo there and is everything else below the scroller black?"""
import subprocess, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
def grab(k):
    f = f'build/bs_{k}.png'
    subprocess.run(['x64sc', '-default', '-warp', '-sounddev', 'dummy', '-autostartprgmode', '1', '+autostart-delay-random',
        '-limitcycles', str(7600000+k*985000+k*19656//7), '-exitscreenshot', f, '-autostart', 'tornado.prg'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    a = np.array(Image.open(f).convert('RGB')).max(2) > 0; os.remove(f); return a
logo = np.array(Image.open('src/logo.png').convert('L')) > 0
with ThreadPoolExecutor(6) as p: F = list(p.map(grab, range(60)))
ref = F[0][235:]; ys, xs = np.where(ref); y0, x0 = ys.min(), xs.min()
ly, lx = np.where(logo); crop = logo[ly.min():ly.max()+1, lx.min():lx.max()+1]
print('logo matches the picture:', (ref[y0:y0+crop.shape[0], x0:x0+crop.shape[1]] == crop).all(), 'at x', x0, 'raster', y0+251)
print('frames whose border differs:', [i for i, a in enumerate(F) if (a[235:] != ref).any()])
print('frames with stray pixels on lines 249-250 beyond the text:', [i for i, a in enumerate(F) if a[234].any()])
