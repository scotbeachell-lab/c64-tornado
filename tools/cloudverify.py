#!/usr/bin/env python3
"""Compares the blended cloud characters in C64 memory with a Python model, and times the far layer's passes."""
import re, socket, subprocess, time, collections
B = 'build/'; near = open(B+'charset.bin', 'rb').read()[:960]; far = open(B+'far.bin', 'rb').read(); h = open(B+'holes.bin', 'rb').read(); h = h[1:1+h[0]]
sym = {l.split()[0]: int(l.split('=')[1].split()[0].strip('$'), 16) for l in open(B+'labels.txt') if '=' in l}
def model(hidx, foff):
    o = bytearray(near)
    for i, c in enumerate(h):
        c &= 127; f = foff if i >= hidx else (foff+1) % 160
        for y in range(8):
            n = near[c*8+y]; b = far[(f & 3)*640+(c//40-1)*320+((c % 40+(f >> 2)) % 40)*8+y]
            m = sum(3 << s for s in (0, 2, 4, 6) if not n >> s & 3); o[c*8+y] = n | b & m
    return o
v = subprocess.Popen(['x64sc', '-default', '-warp', '-sounddev', 'dummy', '-autostartprgmode', '1', '-remotemonitor', '-remotemonitoraddress',
    'ip4://127.0.0.1:6534', '-autostart', 'tornado.prg'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def cmd(c, w=.4):
    s.sendall((c+'\n').encode()); b = b''; e = time.time()+w
    while time.time() < e:
        try: b += s.recv(1 << 16)
        except socket.timeout: pass
    return b.decode(errors='replace')
def mem(a, z): return bytes(int(x, 16) for l in re.findall(r'>C:[0-9a-f]{4}  ((?:[0-9a-f]{2} +){1,16})', cmd(f'm {a:04x} {z:04x}')) for x in l.split())
try:
    for _ in range(100):
        try: s = socket.create_connection(('127.0.0.1', 6534)); break
        except OSError: time.sleep(.1)
    s.settimeout(.1); time.sleep(4)
    bad = 0
    cmd(f"break {sym['rendered']:04x}")     # the compositor is never half way through a character here
    for k in range(12):
        cmd('x', .5); z = mem(0x40, 0x41); c = mem(0x5000, 0x53bf); assert len(c) == 960, len(c)
        d = sum(a != b for a, b in zip(c, model(z[0], z[1]))); bad += d; print(f'pass position {z[0]:2d} offset {z[1]:3d}: {d} bytes differ')
    cmd('del'); cmd(f"trace exec {sym['fcpass']:04x}"); t = cmd('x', 6)
    c = [int(x) for x in re.findall(r'\.C:[0-9a-f]{4}.*?(\d+)\s*$', t, re.M)]
    print('frames per far pass (goal 12):', dict(sorted(collections.Counter(round((b-a)/19656) for a, b in zip(c, c[1:])).items())))
finally: v.kill(); v.wait()
