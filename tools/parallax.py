#!/usr/bin/env python3
"""Tracks both cloud layers over 128 frames (blue = far, grey = near); strips go to build/clouds.png"""
import subprocess, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
N, STEP = 17, 8
def grab(k):
    f = f'build/px_{k}.png'
    subprocess.run(['x64sc', '-default', '-warp', '-sounddev', 'dummy', '-autostartprgmode', '1', '+autostart-delay-random',
        '-limitcycles', str(7000000+19656*k*STEP), '-exitscreenshot', f, '-autostart', 'tornado.prg'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    a = np.array(Image.open(f).convert('RGB')).astype(int); os.remove(f); return a[35:58, 41:341]
with ThreadPoolExecutor(6) as p: F = list(p.map(grab, range(N)))
blue = lambda a: (a[8:, :, 2] > a[8:, :, 0]+60).astype(int)
grey = lambda a: ((a.max(2)-a.min(2) < 20) & (a[:, :, 0] > 60)).astype(int)
def move(a, b):
    s = {d: (a[:, 12+d:-12+d or None] != b[:, 12:-12]).mean() for d in range(0, 12)}
    return int(min(s, key=s.get))
for n, m in (('near', grey), ('far', blue)):
    v = [move(m(a), m(b)) for a, b in zip(F, F[1:])]; print(n, 'pixels per 8 frames', v, 'total', sum(v))
o = np.full((6*28, 300, 3), 40)
for i in range(6): o[i*28:i*28+23] = F[i*3]
Image.fromarray(o.astype('uint8')).resize((1200, 6*28*4), 0).save('build/clouds.png')
