# TORNADO

A one-part Commodore 64 demo (PAL): a large rotating twister over farmland.

![preview](preview.png)

- `make run` builds and starts it in VICE. `tornado.prg` is a single packed file (`LOAD"*",8,1` + `RUN` from `tornado.d64`).
- Needs acme, exomizer, VICE and Python with numpy + Pillow (`python3 -m venv .venv && .venv/bin/pip install numpy pillow`).

## How it works
- **Funnel**: 72 double-height lines in a double-buffered multicolour bitmap. Each line is a slice of a lit, turning cylinder,
  pre-drawn by `tools/gen.py` in 24 widths x 16 turns x 4 pixel shifts (22 KB). Per line the code adds two sway waves,
  a bulge and a twist, picks the slice and copies it with unrolled code. The 32 lines nearest the cloud are redrawn alternately.
- **Speed**: 25 pictures/s, with a rare 3-frame picture (about 3-4%, `tools/profile.py`).
- **Screen**: two parallax cloud layers in multicolour text (the near one scrolls in hardware, the far one is blended into its gaps by the CPU in idle time), bitmap with a raster sky (splits timed by a CIA timer locked to the raster), text scroller.
- **Sprites**: cow, house, car, tree, planks and debris orbit in front of and behind the funnel.
- **Border logo**: the bottom border is opened (24/25-row switch at line 249) and all eight sprites are reused there for `src/logo.png` (192x21), then handed back to the debris at line 281.
- **Sound**: bass+drums, lead, and filtered noise as wind; thunder with each lightning strike.

## Video
`video/` holds the YouTube video, Short and thumbnail pipeline; upload text and rebuild steps are in `video/youtube.md`.

## Tuning
In `tools/gen.py`: `prof` (funnel shape), `A1`/`A2` (sway), `slice_px` (shading), `cols` (sky), `mel`/`chords` (music). The scroll text is at the end of `src/tornado.a`.

## Checks
`tools/shots.py 12 20 60` (screenshots at millions of cycles), `tools/profile.py` (speed), `tools/audio.py` (SID levels),
`tools/cloudcheck.py tornado.prg` (cloud steps per frame), `tools/cloudverify.py` (blended clouds against a model), `tools/splitcheck.py` (screen splits), `tools/borderscan.py` (border logo).

## Licence
MIT, see [LICENSE](LICENSE).
