#!/usr/bin/env python3
"""Real elapsed cycles of render and of a whole displayed frame (VICE monitor traces, a few seconds)."""
import re, socket, subprocess, time, collections
sym = {l.split()[0]: int(l.split('=')[1].split()[0].strip('$'), 16) for l in open('build/labels.txt') if '=' in l}
A, Z = sym['render'], sym['rendered']
v = subprocess.Popen(['stdbuf', '-oL', 'x64sc', '-default', '-warp', '-sounddev', 'dummy', '-autostartprgmode', '1', '-remotemonitor',
    '-remotemonitoraddress', 'ip4://127.0.0.1:6533', '-autostart', 'tornado.prg'], stdout=open('build/vice.log','w'), stderr=subprocess.STDOUT)
try:
    for _ in range(100):
        try: s = socket.create_connection(('127.0.0.1', 6533)); break
        except OSError: time.sleep(.1)
    time.sleep(4); s.settimeout(.2)
    for c in (f'trace exec {A:04x}', f'trace exec {Z:04x}', 'x'):
        s.sendall((c+'\n').encode()); time.sleep(.3)
    buf = b''; end = time.time()+4
    while time.time() < end:
        try: buf += s.recv(1 << 16)
        except socket.timeout: pass
finally: v.kill(); v.wait()
ev = [(int(a, 16), int(c)) for a, c in re.findall(r'\.C:([0-9a-f]{4}).*?(\d+)\s*$', buf.decode(errors='replace'), re.M)]
if len(ev) < 20: print(buf[-1500:].decode(errors='replace')); raise SystemExit('too few samples')
st = [c for a, c in ev if a == A]; r = [q[1]-p[1] for p, q in zip(ev, ev[1:]) if p[0] == A and q[0] == Z]
print('render cycles: min %d avg %d max %d, %d samples' % (min(r), sum(r)/len(r), max(r), len(r)))
print('video frames per picture:', dict(collections.Counter(round((b-a)/19656) for a, b in zip(st, st[1:]))))
