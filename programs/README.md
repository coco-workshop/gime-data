# Test programs

6809 programs that measure GIME timing on a real CoCo 3. Each one sets every GIME and PIA register it depends on and
runs until reset, so the results don't depend on what ran before. They run the same on a stock CoCo 3, a replica
board and a GIME replacement, so results can be compared directly. Measured results are in
[gime87](../gime87/README.md) and [gimez](../gimez/README.md).

## Build

```
python3 programs/build.py GIMETEST.DSK
```

This writes one `.BIN` per program (Disk BASIC `LOADM` format) next to the sources, plus a 35-track Disk BASIC disk
image holding all of them. `build.py` contains a small 6809 assembler for the subset these programs use, so it needs
only Python 3. lwasm produces the same bytes: `lwasm --format=decb -o GTIMING.BIN gtiming.asm`.

GUNDEF, GUNDEF2, GNARROW to GNARROW3, GPALGAP to GPALGAP7, GMMU and GBLINK use instructions this small assembler lacks:
build them with lwasm, for example `lwasm --format=decb -o GNARROW.BIN gnarrow.asm`.

Run a program with `LOADM"GTIMING":EXEC`, using its own name. Every program sets its own CPU speed.

Two generators write some of the sources. The `.asm` files are the source of record; rerun a generator only to change
the programs:

- `gscroll_gen.py` writes `gscr1.asm` to `gscr5.asm`.
- `gracegen.py` writes `grace.asm` and `graceb.asm` from `gtiming.asm`.
- `gracexgen.py` writes `gracex.asm` (`quick`: 2 trials and short holds, for a simulator or emulator).
- `gkeygen.py` and `gtimwgen.py` write `gkey.asm` and `gtimw.asm` from `gtiming.asm`.
- `gvposgen.py` writes `gvpos.asm` from `gtiming.asm`.
- `slowgen.py` writes `gwides.asm` and `gcocos.asm` from `gwide.asm` and `gcoco.asm`.

## Programs

| Program | Measures | How it is read |
|---|---|---|
| GTIMING | HBORD, VBORD and timer interrupt timing at 0.89 and 1.79 MHz. Lost-interrupt count over 60 frames. Timer reload (n+1 vs n+2). Interrupt-enable latching. HBORD/VBORD windows. Native-mode line counts. | analyser + on-screen hex counts |
| GRASTER | Mid-line palette-change staircase (256-pixel graphics) | photo + analyser |
| GPHASE | Each video mode held in turn, to show where /HS sits against E | analyser |
| GRASTER2 | Mode change mid-frame: top half 256-pixel, bottom half 128-pixel graphics | photo + analyser |
| GSCR1 | Screen start ($FF9D/$FF9E) written mid-picture | photo |
| GSCR2 | Horizontal offset ($FF9F) written at every HBORD | photo |
| GSCR3 | $FF9F written mid-line | photo |
| GSCR4 | Fine vertical scroll ($FF9C) written mid-picture | photo |
| GSCR5 | Horizontal virtual screen (HVEN) wrap | photo |
| GSCR6, GSCR6A-D | Where in the line $FF9F is taken: one write per text row, each 8 dots later than the row above. Covers 40, 32, 64 and 80 columns. | photo |
| GWIDE | HBORD/VBORD in the remaining video widths, CoCo mode, and 50 Hz with each LPF | analyser + on-screen counts |
| GRACE, GRACEB | Whether a $FF92 read on the cycle HBORD is set loses it: CoCo mode HRES 000 / 101 | on-screen counts |
| GCOCO | /HS and HBORD phase, and lost HBORDs, in CoCo mode for all eight $FF99 HRES values | analyser + on-screen counts |
| GWIDES, GCOCOS | GWIDE and GCOCO with the rounds at 0.89 MHz (made by `slowgen.py`) | analyser + on-screen counts |
| GRACEX | GRACE's stepped read for FIRQ ($FF93), VBORD and the timer at both speeds, with an analyser calibration pass | on-screen counts + analyser |
| GKEY | Keyboard interrupt flag ($FF92 bit 1): latched edge or level? | on-screen counts while a key is held |
| GTIMW | Timer response to $FF94 / $FF95 writes, 16-bit stores and zero | on-screen times |
| GLPR | $FF98 LPR 111 in native graphics: does the row address advance? | video/photo of the screen |
| GVPOS | Where the picture sits between /FS falls at 60 and 50 Hz (VBORD level sampled every line at two fixed points after HBORD) | on-screen counts |
| GZIO | Whether ROM, PIA and cartridge cycles are stretched in turbo (GIME-Z) | on-screen counts |
| GUNDEF, GUNDEF2 | Undefined mode values: $FF98 bit 6, $FF99 bit 7, CRES = 11 | photo |
| GNARROW, GNARROW2, GNARROW3 | How narrow graphics rows are drawn: HRES 000 and 001, and rows of 20, 40 and 160 bytes | photo |
| GPALGAP to GPALGAP7 | What a palette register access does to the picture: colour, width and position of the mark | photo |
| GMMU | Which bits of the MMU page registers ($FFA0-$FFAF) read back | photo |
| GBLINK | What sets the blink rate of text with the blink attribute: timer value, timer clock, timer interrupt | by eye, or a video |

The header comment of each `.asm` file explains its method and its on-screen layout.

## Photographing the screen

For a reference photo that is clean enough to keep:
- Shoot head-on: phone square to the screen and level with its centre, not from above or to one side.
- Step back and zoom about 2x instead of standing close: it cuts the moire from the monitor's pixel grid.
- Turn the room lights down, so there are no reflections on the screen.
- Fill most of the frame with the screen (picture and border); keep the room out of it.
- One photo per step, with the whole border in view (the border colour names the step); close-ups in addition, not
  instead.

## Logic analyser connections

8 channels at 24 MHz are enough (an fx2lafw-type analyser with sigrok-cli was used). IC numbers are for the
26-3334 board.

| Channel | Signal | Where |
|---|---|---|
| D0 | E | 6809 pin 34 |
| D1 | Q | 6809 pin 35 |
| D2 | R/W | 6809 pin 32 |
| D3 | /IRQ | 6809 pin 3 |
| D4 | /HS | PIA0 ($FF00, IC5) CA1, 6821 pin 40 |
| D5 | /FS | PIA0 ($FF00, IC5) CB1, 6821 pin 18 |
| D6 | marker A (program phase) | PIA1 ($FF20, IC4) PA7, 6821 pin 9 |
| D7 | marker B (pulses: interrupt seen, or setting number) | PIA1 ($FF20, IC4) PA6, 6821 pin 8 |

Connect the analyser's ground clip to board ground. Example capture, which triggers on marker A rising:

```
sigrok-cli -d fx2lafw --config samplerate=24m --samples 2400000 \
  --channels D0=E,D1=Q,D2=RW,D3=IRQ,D4=HS,D5=FS,D6=MA,D7=MB --triggers MA=r --wait-trigger -o gtrig.sr
```

GWIDE, GCOCO and their 0.89 MHz versions need a longer capture (`--samples 120000000`, 5 s) taken while the program is cycling through its
settings. The scripts in [`analysis/`](../analysis/) measure the captures.
