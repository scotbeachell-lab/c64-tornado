#!/usr/bin/env python3
"""tools/shots.py CYCLES... : headless VICE screenshots (millions of cycles) tiled into build/sheet.png"""
import subprocess, sys, os
from PIL import Image
def shot(c):
    f = f'build/s{c}.png'
    p = subprocess.Popen(['x64sc', '-default', '-warp', '-sounddev', 'dummy', '-autostartprgmode', '1', '-limitcycles', str(int(float(c)*1e6)),
        '-exitscreenshot', f, '-autostart', 'tornado.prg'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return p, f
P = [shot(c) for c in sys.argv[1:]]
ims = []
for p, f in P: p.wait(); ims.append(Image.open(f).convert('RGB'))
w, h = ims[0].size; rows = (len(ims)+1)//2
o = Image.new('RGB', (w*2, h*rows))
for k, i in enumerate(ims): o.paste(i, ((k % 2)*w, (k//2)*h))
o.resize((w*4, h*rows*2), 0).save('build/sheet.png')
