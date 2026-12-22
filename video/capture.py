#!/usr/bin/env python3
"""capture.py WORK FRAMES : exact frames of the running demo through VICE's binary monitor.
Writes frames.raw (384x272 palette indexes per frame), pal.bin, and state.raw (16 sprite coords, msb, flash) per frame."""
import socket, struct, subprocess, sys, time, os
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
T, N = sys.argv[1], int(sys.argv[2])
sym = {l.split()[0]: int(l.split('=')[1].split()[0].strip('$'), 16) for l in open('build/labels.txt') if '=' in l}
v = subprocess.Popen(['x64sc', '-default', '-warp', '-sounddev', 'dummy', '-autostartprgmode', '1', '-binarymonitor', '-binarymonitoraddress',
    'ip4://127.0.0.1:6535', '-autostart', 'tornado.prg'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
rid = 0
def rd(n):
    b = bytearray()
    while len(b) < n:
        c = s.recv(n-len(b))
        if not c: raise EOFError
        b += c
    return bytes(b)
def packet():
    h = rd(12); n, typ, err, r = struct.unpack('<IBBI', h[2:]); return typ, err, r, rd(n)
def ask(cmd, body=b''):
    global rid; rid += 1
    s.sendall(struct.pack('<BBIIB', 2, 2, len(body), rid, cmd)+body)
    while True:
        typ, err, r, b = packet()
        if r == rid:
            if err: raise RuntimeError((hex(cmd), err))
            return b
        if typ == 0x62: stops.append(1)
def mem(a, n): return ask(1, struct.pack('<BHHBH', 0, a, a+n-1, 0, 0))[2:]
stops = []
try:
    for _ in range(100):
        try: s = socket.create_connection(('127.0.0.1', 6535)); break
        except OSError: time.sleep(.05)
    s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    a = sym['irq_deb']                      # line 281: everything visible has been drawn
    ask(0x12, struct.pack('<HHBBBB', a, a, 1, 1, 4, 0))
    p = ask(0x91, b'\1'); n = struct.unpack('<H', p[:2])[0]; q = 2; pal = b''
    for _ in range(n): pal += p[q+1:q+4]; q += 1+p[q]
    open(T+'/pal.bin', 'wb').write(pal)
    t0 = time.time()
    with open(T+'/frames.raw', 'wb') as f, open(T+'/state.raw', 'wb') as g:
        for k in range(N):
            stops.clear(); ask(0xaa)
            while not stops:
                if packet()[0] == 0x62: stops.append(1)
            d = ask(0x84, b'\1\0'); hl, w, h, ox, oy, iw, ih, bpp, bl = struct.unpack('<IHHHHHHBI', d[:21])
            img = d[4+hl:] if len(d) >= 4+hl+w*h else d[-w*h:]
            if k == 0: print('buffer', w, h, 'offset', ox, oy, 'inner', iw, ih, 'bpp', bpp, 'len', bl, len(d), hl)
            for y in range(oy-35, oy+237): f.write(img[y*w+ox-32:y*w+ox+352])
            g.write(mem(sym['shpos'], 16)+mem(sym['msb'], 1)+mem(sym['flash'], 1))
    print(N, 'frames in %.0f s' % (time.time()-t0))
finally: v.kill(); v.wait()
