# YouTube: TORNADO

Files in `out/`: `tornado_video.mp4` (1920x1080, 50 fps, 2:03), `tornado_short.mp4` (1080x1920, 50 fps, 30.7 s, one loop of the tune), `thumbnail.png` (1280x720, for the video).

## Video

**Title:** TORNADO: a giant twister on a 1 MHz Commodore 64 (15 KB demo)

**Description:**

A Commodore 64 demo: a large spinning tornado drawn in software, parallax storm clouds, lightning, a raster sky, a flying cow, a logo in the opened border and a SID tune. All in a 15 KB file.

0:00 The demo
0:31 The funnel
0:38 The sway
0:46 The clouds
0:54 The sky
1:01 The debris
1:09 The border
1:17 The sound
1:24 The budget
1:32 The demo again

The funnel is 72 slices of a lit, rotating cylinder, copied line by line into a double-buffered bitmap at 25 pictures a second. No sprites are used in it.

Vibed by LunarjetmaN. Written in 6502 assembly with Python tools; code written with Claude. The picture was captured frame by frame from the real program running in the VICE emulator (PAL), and the sound is the emulated SID. Not yet tested on real hardware.

**Tags:** commodore 64, c64, c64 demo, demoscene, 6502, assembly, sid music, raster bars, retro computing, vice, tornado, 8-bit

## Short

**Title:** A tornado on a 1 MHz Commodore 64 #shorts #c64 #demoscene

**Description:**

A giant software-drawn twister, a flying cow and a SID tune in 15 KB. Vibed by LunarjetmaN, code written with Claude. Captured frame by frame from the VICE emulator; not yet tested on real hardware.

#shorts #c64 #commodore64 #demoscene #retrocomputing #8bit

## Rebuild
WORK is any scratch folder (about 700 MB). From the project folder, after `make`:

    x64sc -default -sounddev wav -soundarg WORK/sid.wav -soundrate 48000 -autostartprgmode 1 -limitcycles 134000000 -autostart tornado.prg   # real time, 2.3 min
    .venv/bin/python video/capture.py WORK 6240
    .venv/bin/python video/make.py WORK sync          # check: the first number is the sound offset
    .venv/bin/python video/make.py WORK short
    .venv/bin/python video/make.py WORK long
    .venv/bin/python video/make.py WORK thumb 1628
