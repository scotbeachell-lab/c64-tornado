#!/usr/bin/env python3
"""Record ~20 s of SID output (real time: VICE makes no sound in warp) and print level and brightness per second."""
import subprocess, numpy as np
subprocess.run(['x64sc', '-default', '-sounddev', 'wav', '-soundarg', 'build/out.wav', '-autostartprgmode', '1', '-limitcycles', '26000000',
    '-autostart', 'tornado.prg'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
b = open('build/out.wav', 'rb').read()      # VICE leaves the header sizes unset on exit
ch, r = int.from_bytes(b[22:24], 'little'), int.from_bytes(b[24:28], 'little')
a = np.frombuffer(b[44:44+(len(b)-44)//2*2], '<i2').astype(float)[::ch]
print(r, 'Hz', len(a)/r, 's, peak', abs(a).max())
for s in range(0, int(len(a)/r)-1, 2):
    x = a[s*r:(s+1)*r]; x = x-x.mean(); f = abs(np.fft.rfft(x)); hz = np.arange(len(f))
    top = [int(k) for k in np.argsort(f[30:2000])[-4:]+30]
    print(f'{s:3d}s rms {x.std():6.0f} centroid {(f*hz).sum()/(f.sum()+1):6.0f} Hz strongest {sorted(top)}')
