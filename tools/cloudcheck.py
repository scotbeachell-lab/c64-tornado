#!/usr/bin/env python3
"""tools/cloudcheck.py PRG : cloud movement in pixels between 40 consecutive frames (should be 0 or 1)."""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
prg = sys.argv[1]; tag = os.path.basename(prg)
def row(k):
    f = f'build/cc_{tag}_{k}.png'
    subprocess.run(['x64sc', '-default', '-warp', '-sounddev', 'dummy', '-autostartprgmode', '1', '+autostart-delay-random',
        '-limitcycles', str(7600000+19656*k), '-exitscreenshot', f, '-autostart', prg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    a = np.array(Image.open(f).convert('L')).astype(int)[35:57, 45:335]; os.remove(f); return a
with ThreadPoolExecutor(4) as p: R = list(p.map(row, range(40)))
def move(a, b):                            # b is a moved left by d
    e = {d: abs(a[:, 12+d:-12+d or None]-b[:, 12:-12]).mean() for d in range(-10, 11)}
    return min(e, key=e.get)
print(tag, [int(move(a, b)) for a, b in zip(R, R[1:])])
