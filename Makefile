# make | make run | make shot
VICE = x64sc -default
PY = $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
all: tornado.prg tornado.d64
build/tables.a: tools/gen.py
	mkdir -p build && $(PY) tools/gen.py
build/raw.prg: src/tornado.a build/tables.a
	acme -f cbm -o $@ -l build/labels.txt src/tornado.a
tornado.prg: build/raw.prg
	exomizer sfx 2061 -q -o $@ $<
tornado.d64: tornado.prg
	c1541 -format "tornado,26" d64 $@ -write $< tornado >/dev/null
run: tornado.prg
	$(VICE) -autostart tornado.prg
CYC = 40000000
shot: tornado.prg
	-$(VICE) -warp -sounddev dummy -limitcycles $(CYC) -exitscreenshot build/shot.png -autostart tornado.prg >/dev/null 2>&1
clean:
	rm -rf build tornado.prg tornado.d64
.PHONY: all run shot clean
