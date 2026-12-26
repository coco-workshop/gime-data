# GIME87 timing: interrupts, sync and frame, measured

Shared reference for anything whose software or hardware depends on CoCo 3 video or interrupt timing: games (raster
splits, music timers, frame pacing), tools, GIME replacements and emulator checks. Started 2026-12-10.
Rule for this file: every measurement of this kind goes here, with who measured it, on what, and how.

Each value says where it came from:
- **measured**: logic analyser or on-screen count on Daniel Spears' machine, with the date;
- **files**: read from a design, emulator or documentation source (named);
- **to measure**: not yet known.

## Machine and method (2026-12-10)
- Stock Tandy CoCo 3 (26-3334 board) with its original **GIME87** (1987 GIME), an **HD6309 in 6809 mode** on a Bysontech
  DAT board in the CPU socket; FujiNet cartridge and serial cable attached (no path to /IRQ or the GIME's timing; XRoar
  agrees wherever it models the same thing). The measured items are the GIME's; the CPU only polls and counts.
- Test program **GTIMING** ([`programs/gtiming.asm`](../programs/gtiming.asm); every test program is in
  [`programs/`](../programs/README.md)). Sets every GIME register it uses, interrupts masked,
  polls $FF92. CoCo-compatible mode ($FF90 = $EC, $FF98/$FF99 = 0, $FF9C = $0F, $FF9D = $E0, as BASIC sets them).
- HiLetgo 8-channel 24 MHz analyser (41.7 ns per sample), sigrok-cli. Channels: E (6809 pin 34), Q (35), R/W (32),
  /IRQ (3), /HS = PIA0 IC5 pin 40 (CA1), /FS = PIA0 IC5 pin 18 (CB1), markers on PIA1 IC4 pins 9 and 8 (PA7, PA6).
- [`captures/`](../captures/) holds the captures. From the repository root,
  `python3 analysis/analyse.py captures/gtrig-*.sr captures/count-phase-*.sr` reproduces every number in this section.

## CoCo-compatible mode (measured 2026-12-10, same at 0.89 and 1.79 MHz)

| Item | GIME87 | Notes |
|---|---|---|
| Line (/HS period) | **63.71 us** | 912 dots of 14.318 MHz = 63.70 us |
| /HS low | **5.04 us** | |
| Frame (/FS period) | **16 753.3 us = 263 lines** | also from the on-screen count: 60 frames = 15 780 HBORDs |
| /FS low | **254.8 us = 4 lines** | |
| HBORD | /IRQ falls **11.17 us before /HS falls** | not "on the falling edge of HSYNC" as often written |
| VBORD | /IRQ falls **1783.6 us before /FS falls** | 28 lines before /FS, 9.6 us after an /HS fall |
| Timer, line clock (TINS = 0) | ticks **on the /HS falling edge** | |
| Timer, fast clock (TINS = 1) | **279.4 ns** per count | reload 99 gave 27.94 us |
| Timer reload | **n + 1** | 1987 GIME; reload 6 on the line clock = every 7 lines |
| $FF92 read | **never loses an interrupt** in this mode ($FF99 = 0) | HBORD + timer polled at both speeds, 60 frames: none lost. Other modes can: see [Lost HBORDs](#lost-hbords) |
| CPU clock | E 1.125 us (0.89 MHz) / 0.542 us (1.79 MHz), 50 % duty; Q leads E by a quarter cycle | |

On-screen GTIMING results (HB = HBORDs in 60 frames, TM = timer interrupts with reload 6 on the line clock):
stock CoCo 3 3DA4 / 08CE at both speeds.

## Native CoCo 3 modes (measured 2026-12-10, GTIMING screen counts over 10 frames and analyser at 16 MHz)

| $FF99 LPF (bits 6-5) | Documented | Frame | VBORD: /IRQ falls before /FS falls |
|---|---|---|---|
| 00 | 192 lines | **263 lines** | **1783.6 us** (28 lines), as CoCo-compatible mode |
| 01 | 200 lines | **263** | **1465.1 us** (5 lines later) |
| 10 | reserved ("zero/infinite") | **263: /HS and /FS keep running** | **none: VBORD never comes** |
| 11 | 225 lines | **263** | **764.4 us** (16 lines later) |

- HBORD is 11.2 us before the /HS fall in every mode. The visible line count moves VBORD, not the frame.
- LPF 10: sync continues and the whole screen becomes border (with a black border the monitor shows black; it does
  not lose sync). Sock Master's GIME reference: set during the vertical border it gives zero lines (all border),
  during graphics infinite lines; "mostly useless", perhaps a vertical overscan trick. No software, demo or game known
  to use it (searched 2026-12-10: Sock Master's reference, cococommunity.net, MAME gime.cpp notes).
- **Enabling an interrupt while its source is active (measured, GTIMING latch test, 32 random trials each):** a
  disabled source never shows in $FF92. Enabling it after its event and reading $FF92 at once: HBORD set 18/32,
  VBORD 9/32, timer 1/32 (chance). The timer is an event; HBORD and VBORD act as levels ("in the horizontal / vertical
  border"): enable one inside the border and it fires at once.
- **HBORD / VBORD windows (measured, GTIMING sweep, CoCo-compatible mode):** the HBORD level is active from HBORD for
  about 28 us (ends 27-30 us after it), inactive for the ~35 us active picture; the VBORD level is active from VBORD for
  about 64-73 lines, i.e. the 71 lines outside a 192-line picture in a 263-line frame. Precision +-1.4 us / +-4.5 lines.
  Native modes not swept yet.
- Captures `captures/native-modes-a.sr`, `-b.sr` hold all four modes; `analysis/analyse.py` splits them by mode.

Photo of the screen (cropped to the screen): [GTIMING, round 03](photos/gtiming-round03.jpg), the whole GTIMING screen
(CoCo-mode counts, native modes, window sweeps and latch test).

## Video widths, FIRQ and CPU clock (measured 2026-12-10)

| $FF99 HRES / $FF98 | HBORD: /IRQ falls before /HS falls | VBORD: /IRQ falls before /FS falls |
|---|---|---|
| hr0 = 0: 256 / 512 px graphics, 32 / 64 column text | **11.17 us (160 dots)** | **1783.6 us** |
| hr0 = 1: 320 / 640 px graphics, 40 / 80 column text | **6.70 us (96 dots)** | **1783.6 us** |

- HBORD depends only on hr0: 64 dots later for the 640-dot widths. hr2 and text / graphics change nothing. VBORD is at
  the /FS dot in every width. (XRoar's 1986 formula moves HBORD 66 dots and VBORD by width.) `captures/widths.sr`.
- FIRQ ($FF93) behaves as IRQ: HBORD counted over 10 frames 263 lines a frame; enabling during the border fires at
  once (16 / 32 HBORD, 12 / 32 VBORD random trials, the same as IRQ within the spread).
- E / Q from the captures: 0.89 MHz period 1125 ns, E high ~560-580 ns, Q rises ~290 ns before E; 1.79 MHz period
  ~559 ns, E high ~290-310 ns, Q rises ~125-140 ns before E (all within one analyser sample of the 28.636 MHz master
  clock divisions: 16 / 8 and 8 / 4 periods of 34.9 ns).

## Horizontal phase and mid-line raster (measured 2026-12-10)
Programs GRASTER (mid-line palette staircase), GPHASE (every video mode held for the analyser) and GRASTER2 (top half
256-pixel, bottom half 128-pixel graphics), in `programs/graster.asm`, `gphase.asm`, `graster2.asm`;
`analysis/phase.py` measures the captures (`captures/graster-*.sr`, `gphase-*.sr`, `graster2-*.sr`). Photos through an RGB2HDMI (re-locks to each /HS). Photos of the
screen, retaken 2026-12-19 on the same machine: [GRASTER](photos/graster.jpg), [GRASTER2](photos/graster2.jpg). GRASTER2's
photo shows a short white tick just past the picture's right edge, on the line where the top half ends; that line's
$FF99 write (to 128-pixel graphics) lands partway through it, so it starts in one mode and ends in the other.
Seen in both photos taken; not measured, and the cause is not established.

**/HS, HBORD and the picture move against the CPU clock (E) with the video mode; /FS and VBORD do not.**

| Mode ($FF98 / $FF99 HRES) | E falls after /HS | /HS shift vs 128-px graphics | /FS after /HS |
|---|---|---|---|
| graphics HRES 0-1 (16 / 20 bytes a row), 2 colours | 1.6 dots | 0 | 133 dots |
| graphics HRES 2-3 (32 / 40), 2 colours | 5.6 | 4 earlier | 137 |
| graphics HRES 4-5 (64 / 80), 2 colours | 7.6 | 6 earlier | 139 |
| graphics HRES 6-7 (128 / 160), 2 colours | 1.6 | 8 later | 125 |
| text HRES 0-3 (with or without attributes); CoCo mode with $FF99 HRES 000-011 (HRES 000 as BASIC leaves it) | 5.6 | 4 earlier | 137 |
| text HRES 4-7; CoCo mode with $FF99 HRES 100-111 | 7.6 | 6 earlier | 139 |

- **The graphics rows were measured with 2 colours only** (GPHASE), which this table did not say until 2026-12-25. With more
  colours the shift is different: it follows the width of a dot, not the HRES bits. Luc Dion measured all 32 graphics settings on
  a 1987, to the CPU cycle ([gime-measurements](https://github.com/Frozenbeefpie/gime-measurements), section 3, CC BY 4.0): e.g. 160 bytes in 16
  colours (320 pixels) behaves as 32 bytes in 2 colours, not as 160 bytes in 2 colours. Not repeated on the machines used here.
- E phase is taken mod one E cycle and is the same at 0.89 and 1.79 MHz. The shift depends only on the mode: 80 mode
  writes at stepped points in the line gave the same result. 1 dot = 69.8 ns.
- A mode change makes that one line longer or shorter by the difference (e.g. 908, 910, 916, 926 dots).
- HBORD stays 160 dots before /HS (hr0 = 0). VBORD falls 2 dots before the /FS dot, 28 lines earlier (192 lines).
- Visible to software: in GRASTER2's 128-pixel half, SYNC on HBORD wakes, and every write after it lands, one CPU
  cycle later than in the 256-pixel half.
- Mid-line palette writes (GRASTER, 1.79 MHz): each extra CPU cycle moves the colour change exactly 8 dots; clean
  edges, no glitch dots seen through the RGB2HDMI.
- Practical: a raster routine timed in one mode can land a cycle off in another; time it in the mode it will run in.

## Other modes and 50 Hz (measured 2026-12-13, GWIDE: analyser at 24 MHz and a photo of its counts)
Program `programs/gwide.asm`; capture `captures/gwide.sr`, measured with `analysis/gwide_analyse.py`.

| Setting | HBORD before /HS fall | VBORD before /FS fall | Lines a frame |
|---|---|---|---|
| 60 Hz, native graphics or text, hr0 = 0 (HRES x00, x10: incl. 110) | 11.2 us (160 dots) | 28 lines | 263 |
| 60 Hz, native graphics or text, hr0 = 1 (incl. 011, 111) | 6.7 us (96 dots) | 28 lines | 263 |
| 60 Hz, CoCo mode, $FF99 HRES 000 / 001 / 101 | 160 dots in all three (hr0 does not move it in CoCo mode) | 28 lines | 263 |
| **50 Hz** ($FF98 bit 3), native graphics HRES 000, LPF 0 / 1 / 3 | 160 dots | **52 / 47 / 36 lines** | **314** |
| 50 Hz, LPF 2 | 160 dots | no regular VBORD (two seen, 293.3 and 292.9 lines before /FS, off the line grid) | 314 |
| 50 Hz bit in CoCo mode | 160 dots | 52 lines | 314 (the bit works in CoCo mode) |

/HS and HBORD move together with the per-mode phase above, in every mode tried. At 50 Hz the line (63.71 us), /HS low
(5.04 us) and /FS low (4 lines) are unchanged; VBORD moves 24 lines further from /FS than at 60 Hz (52 vs 28 for
192 lines) and the frame gains 51 lines. Where the extra lines sit around the picture is not measured yet.

Photo of the screen: [GWIDE, round 18](photos/gwide-round18.jpg).

### Lost HBORDs

In text HRES 110 / 111 and CoCo mode with HRES 101, a program polling $FF92 every
8 cycles lost one HBORD on every other frame (always the same line, one or two after VBORD's; /IRQ never fell for it):
4-5 fewer in 2630. Stepped-read test GRACE (2026-12-13, CoCo mode HRES 000, 1.79 MHz): a single $FF92 read moved one
CPU cycle at a time across the HBORD set point **never lost it** (15 trials per cycle, 32 cycles; the read switches from
missing it to seeing it between two adjacent cycles). Repeated in CoCo HRES 101 (GRACEB, one of the modes that lost
them): the read at one cycle **lost the HBORD in all 15 trials, in every round**; the cycles either side behave as in
HRES 000. **So a GIME87 $FF92 read that lands on the moment HBORD is set clears the flag without returning it** (and
/IRQ never falls for it). The window is narrower than one CPU cycle: whether a read can land in it depends on the
mode's dot phase against the CPU clock (HRES 000: no; HRES 101: yes). Where the window lies: see the 0.89 MHz section
below. VBORD, the timer and FIRQ ($FF93): see GRACEX below.

Photos of the screen: [GRACE](photos/grace.jpg); GRACEB on the second GIME87: [GRACEB](photos/second/graceb.jpg).

### CoCo mode, all eight HRES values (measured 2026-12-13, GCOCO)

Program `programs/gcoco.asm` (GWIDE's method in CoCo-compatible mode, $FF98 = 0, $FF99 HRES 000-111, 1.79 MHz);
capture `captures/gcoco.sr` (HRES 001-111; HRES 000 fell outside the 3 s capture) and a photo of its counts (HBORDs in
10 frames, hex). Edge positions are averages over about 500 edges per setting; 1 analyser sample = 41.7 ns.

| $FF99 HRES | /HS fall after E fall | HBORD /IRQ fall after E fall | /FS fall after /HS fall | HBORDs counted (2630 = none lost) |
|---|---|---|---|---|
| 000 | (GTIMING) | +176 ns (GTIMING captures `gtrig-179mhz.sr`, 1100 HBORDs) | not captured | 0A46 |
| 001, 010, 011 | +165 ns | +176 ns | 9.54-9.58 us | 0A46 |
| 100, 110, 111 | +25 ns | +36 ns | 9.67-9.71 us | 0A41 |
| 101 | +25 ns | +36 ns | 9.67-9.71 us | 0A42 |

- In CoCo mode the horizontal phase follows $FF99 HRES bit 2 as written: with it set, /HS and HBORD come 140 ns
  (2 dots) earlier against E, as native text HRES 4-7 in the table above. /FS does not move (its fall sits 208-250 ns
  after an E fall in every setting; 2 edges per setting, so coarse), so /FS falls 2 dots later after /HS.
- Unchanged in every setting: 263 lines, /HS low 5.04 us, /FS low 4 lines, HBORD 11.2 us before /HS, VBORD 28.0 lines
  before /FS.
- Every setting whose HBORD /IRQ falls 36 ns after E lost about 5 HBORDs in 2630 while polling $FF92; the +176 ns
  settings lost none. HRES 000 (BASIC's mode) is in the +176 ns group: GTIMING's captures, which run in that mode,
  put its HBORD /IRQ fall 176 ns after an E fall at 1.79 MHz and 735 ns after one at 0.89 MHz (as HRES 0xx in GCOCOS).
- Native modes not covered by this table: GWIDE's native graphics HRES 110 / 111 (settings 4-5) put the HBORD /IRQ fall 104 ns
  before an E fall, and lost none.

Photo of the screen: [GCOCO, round 0C](photos/gcoco-round0c.jpg).

### At 0.89 MHz, and where the read-loss window lies (measured 2026-12-13, GCOCOS and GWIDES)

Programs `programs/gcocos.asm` and `programs/gwides.asm` (GCOCO and GWIDE with the rounds at 0.89 MHz, generated by
`programs/slowgen.py`); captures `captures/gcocos.sr`, `captures/gwides.sr` (5 s each; setting 1 fell outside both)
and photos of both results screens.

- **Nothing lost at 0.89 MHz:** every 60 Hz setting counted 0A46, the 50 Hz settings 0C44 (LPF 2: 0FFF, no VBORD),
  in both programs.
- **The mode phase is the same at 0.89 MHz:** /HS, HBORD and /FS against each other as at 1.79 MHz in every setting
  (HBORD 11.2 / 6.7 us before /HS; /FS 9.54 us after /HS for text HRES 0xx and CoCo HRES 0xx, 9.71 us for text and
  CoCo HRES 1xx, 8.71 us for graphics HRES 110 / 111, 9.29 us for graphics HRES 000), 263 / 314 lines, VBORD 28 / 52
  / 47 lines before /FS. E falls 5.6 dots after /HS in text HRES 0xx, as at 1.79 MHz.

HBORD /IRQ fall against the E fall of the CPU cycle it lands in (negative = before that cycle's E fall; E is high
for the last ~565 ns of a 0.89 MHz cycle and the last ~280 ns of a 1.79 MHz cycle), and what polling $FF92 did:

| Speed | HBORD /IRQ fall | Modes | Polling $FF92 |
|---|---|---|---|
| 0.89 MHz | 670 ns before E falls (E low) | graphics HRES 110 / 111 | nothing lost |
| 0.89 MHz | 523 ns before (just after E rises) | text and CoCo HRES 1xx | nothing lost |
| 0.89 MHz | 383 ns before (E high) | text and CoCo HRES 0xx | nothing lost |
| 0.89 MHz | 104 ns before (E high) | graphics HRES 000 at 50 Hz | nothing lost |
| 1.79 MHz | 104 ns before (E high) | graphics HRES 110 / 111 | nothing lost |
| 1.79 MHz | **36 ns after the previous E fall** | text HRES 110 / 111, CoCo HRES 1xx | **lost** (GRACEB: a read ending just before it) |
| 1.79 MHz | 176 ns after the previous E fall | CoCo HRES 0xx | nothing lost; a read ending just before it returns 0 and the flag stays for the next read (GRACE) |

**Reading these together:** a $FF92 read returns flags set as late as 104 ns before its E fall, so it does not take
them at the start of the cycle (a flag set 523 ns before E falls, just after E rises at 0.89 MHz, is returned, not
lost). The flag is cleared some time after E falls: a flag set 36 ns after the read's E fall is cleared unseen, one
set 176 ns after it is not. So a flag is lost if it is set inside a window that opens somewhere between 104 ns before the
read's E fall and 36 ns after it, and closes somewhere between 36 and 176 ns after that E fall (narrowed by GRACEX
below: it closes before 74 ns). The window's exact edges are not measured: the video modes only offer the phases above.

Photos of the screen: [GCOCOS, round 04](photos/gcocos-round04.jpg), [GWIDES, round 03](photos/gwides-round03.jpg).

### FIRQ, VBORD and the timer (measured 2026-12-13, GRACEX)

Program `programs/gracex.asm` (generated by `programs/gracexgen.py`): GRACE's stepped read for nine configurations,
32 read positions one CPU cycle apart, 15 trials each, photographed twice (identical); and a calibration capture
(`captures/gracex.sr`, measured with `analysis/gracex_analyse.py`) of where each VBORD and timer /IRQ falls against E.
The timer sweeps restart the timer ($FF94 write) for each trial, so each sweep's event sits one 279 ns timer step
further than the one before.

| N | Source | Speed | /IRQ falls after the previous E fall | Switch step | Lost |
|---|---|---|---|---|---|
| 1 | HBORD via **$FF93** (FIRQ), CoCo HRES 101 | 1.79 | /FIRQ not captured (HBORD: 36 ns) | 06-07 | **7/15 at step 06** (the cycle GRACEB lost on $FF92), 1/15 at 03 |
| 2 | VBORD | 1.79 | 229 ns | 07 | none |
| 3 | VBORD | 0.89 | 240 ns | 07 | none |
| 4 | timer, reload 399 | 1.79 | 354 ns (205 ns before the next E fall) | 11 | none |
| 5 | timer, reload 400 | 1.79 | **74 ns** | 12 | none |
| 6 | timer, reload 399 | 0.89 | 912 ns (205 ns before the next E fall) | 0C | none |
| 7 | timer, reload 400 | 0.89 | **74 ns** | 0D | none |
| 8 | timer, reload 401 | 0.89 | 354 ns | 0D | none |
| 9 | timer, reload 402 | 0.89 | 633 ns | 0D | none |

- **$FF93 (FIRQ) loses flags too**, at the same CPU cycle as $FF92 in GRACEB, but in 7 of 15 trials instead of 15 of
  15, and the switch spreads over steps 03-07. Most likely the CPU wakes from SYNC one cycle earlier or later from
  trial to trial, because /FIRQ falls only about 36 ns after E falls (not proven).
- **VBORD and the timer behave as HBORD would at their phases:** nothing lost at any of the eight points.
- The timer phases in the calibration capture: a reload with an even number of 279 ns ticks per CPU cycle keeps one
  phase (reload 399 at both speeds), others step through the 279 ns grid (74 / 354 ns at 1.79 MHz; 74 / 354 / 633 /
  912 ns at 0.89 MHz). Which grid point each sweep used is inferred from the reload, and agrees with the switch steps
  (one cycle later whenever the event moves past an E fall).

Photos of the screen, one per setting: [1](photos/gracex-1.jpg), [2](photos/gracex-2.jpg), [3](photos/gracex-3.jpg), [4](photos/gracex-4.jpg), [5](photos/gracex-5.jpg), [6](photos/gracex-6.jpg), [7](photos/gracex-7.jpg), [8](photos/gracex-8.jpg), [9](photos/gracex-9.jpg).

### Where the read-loss window lies

Every phase measured so far, as the time from a read's E fall to the /IRQ fall of a flag set near it (negative = the
flag is set before the read's E fall):

| Flag set | Result | Source |
|---|---|---|
| 205 ns before | returned by the read | timer (1.79 and 0.89 MHz) |
| 104 ns before | returned by the read | HBORD, graphics HRES 110/111 (1.79 MHz); 0.89 MHz at 50 Hz |
| **36 ns after** | **lost** (cleared unseen) | HBORD, text HRES 110/111 and CoCo HRES 1xx (1.79 MHz); also via $FF93 |
| 74 ns after | not returned, kept for the next read | timer (1.79 and 0.89 MHz) |
| 176 ns after and later | not returned, kept | HBORD CoCo HRES 0xx; VBORD (229-240 ns) |

**So a flag is lost if it is set within a window that opens between 104 ns before the read's E fall and 36 ns
after it, and closes between 36 and 74 ns after that E fall.** The times are /IRQ pin edges against the E pin, each
the mean of many edges taken with 41.7 ns samples (the analyser is not locked to the CoCo's clock, so the means are
finer than one sample; the 36 and 74 ns points are about one sample apart). **The clear itself, seen directly:** when a read clears the last pending flag, /IRQ rises. In every capture (over
100 000 reads, `analysis/irq_release.py`) /IRQ rises 56-60 ns after the read's E fall, at both speeds, which sits
inside the 36-74 ns bound from the table. A rising edge depends on how fast /IRQ is pulled up, so the internal clear
may come somewhat earlier than its pin edge; not measured. Not measured either: the window's opening edge
more closely (no source lands between 104 ns before and 36 ns after), and the /FIRQ pin itself.

### Data bus and /FIRQ (measured 2026-12-13, analyser channels D4 / D5 moved)

Two captures with analyser D4 on data bus bit 4 (6809 pin 27) and D5 on /FIRQ (6809 pin 4) in place of /HS and /FS
(`captures/gwide_db4.sr`, GWIDE, 0.84 s; `captures/gracex_firq.sr`, GRACEX; `analysis/db4_firq.py`):

- **A $FF92 read passes the flag straight to the bus.** In read cycles that HBORD's /IRQ fell inside (graphics HRES
  000 and 110, /IRQ 104 ns before E falls), data bit 4 rose about 42 ns after /IRQ fell (8 of 9 events; 1 at 83 ns;
  one sample = 41.7 ns), before that read's E fall. So the read is not latched at the start of the cycle; the bus
  follows the flags until the CPU takes the data at E fall. The window's opening edge is then about this delay plus the
  CPU's data setup time before E fall (the setup time is the CPU's, not measured here).
- **/FIRQ falls 36 ns after an E fall** (mean of 965 edges) for HBORD in CoCo HRES 101 at 1.79 MHz, the same as /IRQ
  in that mode.
- **/FIRQ rises 78 ns after the E fall of the $FF93 read** that clears it (965 reads; /IRQ: 56-60 ns after $FF92 reads).
  Rising edges depend on the pull-up, so whether the $FF93 clear itself is later is not measured.

## Keyboard interrupt and timer writes (measured 2026-12-13, GKEY and GTIMW, photos of the screen)

**Keyboard interrupt ($FF92 bit 1, EI1): latched on the edge.** GKEY (`programs/gkey.asm`): all keyboard columns low
($FF02 = 0), EI1 enabled, 256 reads of $FF92 per pass, counting reads with bit 1 set. Holding a key showed a brief
non-zero count as it went down, then 0000 for as long as it was held (a level would show 0100). Each read clears the
flag; it is set again only by a new falling edge. Seen by eye on the live screen; the counts during the press (contact
bounce) were not recorded.

**Timer writes** (GTIMW, `programs/gtimw.asm`; fast clock, 1.79 MHz; times in 22-cycle polling loops of 12.3 us):

| Test | Result | Meaning |
|---|---|---|
| reload $07D0 written ($FF95, then $FF94) | first event after 2D, then every 2C-2D | period (n+1) x 279.4 ns = 559 us |
| $FF95 rewritten half way through a period | next event after 14 | **writing $FF95 does not restart the count** |
| $FF94 rewritten half way through a period | next event after 2D | **writing $FF94 restarts it** |
| reload $00FF running, STD #$0100 to $FF94 (MSB written first) | first period 0B, then 05 | **the MSB write restarts with the old LSB ($01FF); the new LSB applies from the next reload** |
| running, STD #$0000 to $FF94 | flag not set at once; one event after 04, then none | the MSB write restarts with the old LSB ($00D0); after that event the reload is zero and **the timer stops** |
| stopped (zero), timer IRQ enable off, then on | flag set at once, then none | **enabling the timer interrupt while the timer is stopped at zero sets the flag once** |

Repeated every pass (photographed at pass 9).

Photos of the screen: [GKEY](photos/gkey.jpg), [GTIMW, pass 09](photos/gtimw.jpg).

## $FF98 LPR 111 in native graphics (measured 2026-12-13, GLPR, video of the screen)

GLPR (`programs/glpr.asm`): native 256-pixel 2-colour graphics, 192 lines; picture row 0 holds vertical bars, rows
1-191 horizontal bands of 8 rows. Switching $FF98 between LPR 000 and LPR 111 at VBORD every 3 s: with **LPR 111 the
whole 192-line picture shows row 0** (vertical bars top to bottom: the row address never advances); with LPR 000 the
bands, with one line of bars at the top. Repeated in every switch of the 9 s recording. Text modes with LPR 111 and
LPR 111 combined with $FF9C (fine scroll) were not tested.

## Picture position between /FS falls, 60 and 50 Hz (measured 2026-12-13/14, GVPOS)

GVPOS (`programs/gvpos.asm`): native graphics HRES 000 (and CoCo mode at 50 Hz), 1.79 MHz. After a /FS fall (PIA0 CB1
flag) it wakes on each HBORD with SYNC ($FF92 HBORD enabled, IRQ masked in the CPU), so the sample point is the same on
every line. At a fixed delay after the wake it enables VBORD in $FF93 and reads it (the flag acts as a level: set =
vertical border), one sample a line. START = HBORD count of the first picture line, END = of the first border line after
the picture, LINES = HBORDs from one /FS fall to the next. Two sample points a line: E (early) and L (45 CPU cycles
later).

| Setting | START E | START L | END (E and L) | Picture lines | LINES |
|---|---|---|---|---|---|
| 60 Hz, LPF 0 (192) | 44 | 43 | 235 | 191 / 192 | 263 |
| 60 Hz, LPF 1 (200) | 42 | 41 | 240 | 198 / 199 | 263 |
| 60 Hz, LPF 3 (225) | 27 | 26 | 251 | 224 / 225 | 263 |
| **50 Hz, LPF 0** | **71** | **70** | **262** | 191 / 192 | **314** |
| **50 Hz, LPF 1** | **67** | **66** | **267** | 200 / 201 | **314** |
| **50 Hz, LPF 3** | **54** | **53** | **278** | 224 / 225 | **314** |
| 50 Hz, CoCo mode (VDG text) | 71 | 70 | 262 | 191 / 192 | 314 |

- START differs by one between E and L in every setting and END does not: the vertical border ends (picture starts)
  between the two sample points in the line, while it starts again (picture ends) outside that span. "Picture lines" is
  END - START for E / L.
- At 50 Hz the frame is 314 lines (as GWIDE); the picture ends 52 / 47 / 36 lines before the next /FS fall, as GWIDE's
  VBORD-before-/FS (52 / 47 / 36 lines).
- Of the 51 extra lines at 50 Hz (314 vs 263), 27 go above the picture (LPF 0: start 71 instead of 44) and 24 below it.
  The 50 Hz bit sets the same position in CoCo mode.
- Lines are counted from the first HBORD after the /FS fall.
- An earlier version of GVPOS (five rounds, 2026-12-13) polled $FF92 and sampled right after HBORD, with a varying delay;
  its counts moved by one line between rounds (60 Hz LPF 1 end 241 or 240, 50 Hz LPF 3 end 278 or 279). The fixed
  sample point above gives one value.

Photo of the screen: [GVPOS](photos/gvpos.jpg) (two sample points a line).

## A second GIME87 (measured 2026-12-15)

Second stock CoCo 3 (26-3334 board) with its original GIME87; 6309 CPU, Triad memory board and a Protector DAT board.
Same programs, same analyser channels, captures `captures/coco3-2-gcoco.sr` and `captures/coco3-2-gracex.sr`.

| Test | Second GIME87 | First GIME87 |
|---|---|---|
| GTIMING screen | HB 3DA4 at both speeds; TM 08CE at 1.79 MHz, 08CF at 0.89 MHz; native LPF 0A46 / 0A46 / 0FFF / 0A46; latch test 18, 9, 1 of 32 | the same (TM 08CE at 0.89 MHz: one timer interrupt in the 60-frame count, which depends on where the timer stands when counting starts) |
| GRACEB | $56-$63 0F0, $64 00F (all 15 lost), $65-$75 F00 | the same |
| GVPOS (all 14 rows) | as the table above | the same |
| GCOCO counts | HRES 000-011 0A46, 100 0A41, 101 0A42, 110/111 0A41 | the same |
| GCOCO capture | line 63.71 us, 263 lines, /HS low 5.04 us, /FS low 4 lines, HBORD 11.2 us before /HS, VBORD 1783.6 us before /FS; HBORD /IRQ 174.4 ns after E fall (HRES 0xx), 34.0 ns (1xx) | the same; 175.8 / 36.0 ns |
| GRACEX screens (all nine) | the same switch steps; FIRQ lost 7/15 at step 06, 1/15 at 03 | the same |
| GRACEX capture | VBORD and timer /IRQ falls in the same 41.7 ns sample bins (VBORD 208/250 ns; timer R399 1.79 MHz 333/375 ns, mean 351) | the same bins (mean 354) |

The two chips agree everywhere, within the analyser's 41.7 ns sample step. The HBORD phase averages (over about 2900
HBORDs each) differ by 1.5-2 ns, below what a single sample resolves. HRES 000, outside the first chip's GCOCO capture,
gives 174.4 ns here, as GTIMING's 176 ns on the first chip.

Photos of the second GIME87's screens: [GTIMING, round 02](photos/second/gtiming-round02.jpg),
[GRACEB](photos/second/graceb.jpg), [GCOCO, round 06](photos/second/gcoco-round06.jpg), [GVPOS](photos/second/gvpos.jpg), GRACEX settings [1](photos/second/gracex-1.jpg), [2](photos/second/gracex-2.jpg), [3](photos/second/gracex-3.jpg), [4](photos/second/gracex-4.jpg), [5](photos/second/gracex-5.jpg), [6](photos/second/gracex-6.jpg), [7](photos/second/gracex-7.jpg), [8](photos/second/gracex-8.jpg), [9](photos/second/gracex-9.jpg).

## Scroll and screen-start registers mid-frame (photographed 2026-12-12, 1.79 MHz)
Programs GSCR1-GSCR6D (`programs/gscr1.asm`-`gscr6d.asm`; GSCR1-5 generated by `programs/gscroll_gen.py`): native 40-column text, 8 lines a row;
screen A at physical $74000 holds A-Z, screen B at $76000 holds 0-9. Photos through an RGB2HDMI; retaken 2026-12-19 on
the same machine, each linked in the table. In 32 and 64 columns the last row of GSCR6A and GSCR6B ends in 8 stray
characters: shifted 8 characters, that row reads past the screen data the program writes.

| Test | Write | GIME87 shows | Meaning |
|---|---|---|---|
| [GSCR1](photos/gscr1.jpg) | $FF9D/$FF9E screen start changed at the 171st HBORD (mid-picture) | screen A only | screen start is taken once per frame |
| [GSCR2](photos/gscr2.jpg) | $FF9F horizontal offset = line count (mod 16) at every HBORD | every line starts at its own offset (glyphs scrambled line by line) | $FF9F written at HBORD applies to the line that follows |
| [GSCR3](photos/gscr3.jpg) | $FF9F = 0 at HBORD, then 4 (8 characters) about 70 CPU cycles later, mid-picture | unshifted, rows start "ABCD" | $FF9F is taken once per line, after HBORD and before the mid-line write |
| [GSCR4](photos/gscr4.jpg) | $FF9C fine vertical scroll 0 -> 3 at the 171st HBORD | no change | fine scroll is taken once per frame |
| [GSCR5](photos/gscr5.jpg) | $FF9F = $FC (256-byte rows, offset 248) | each row wraps within its own 256 bytes ("OPQRSTUV" then "ABCD") | horizontal wrap stays in the row |
| [GSCR6](photos/gscr6.jpg) | $FF9F = 4 in each text row, row r writing 8r dots later than row 0 (row 0 at GSCR3's timing, row 12 at GSCR2's); reset to 0 after the picture start | rows 0-11 shifted 8 characters, rows 12-23 unshifted (photographed 2026-12-12) | $FF9F is taken between 18 and 10 dots before the first picture dot |
| [GSCR6A](photos/gscr6a.jpg) / [6B](photos/gscr6b.jpg) | GSCR6 in 32 / 64-column text (256-dot picture, which starts 64 dots later in the line than 40 columns) | every row shifted, rows 0-23 (photographed 2026-12-12) | in these modes $FF9F is taken later than the latest write (64 dots after the 40-column take window, so under 50 dots before the first picture dot) |
| [GSCR6C](photos/gscr6c.jpg) | GSCR6 in 80-column text (640-dot picture, as 40 columns) | rows 0-11 shifted, 12-23 unshifted (photographed 2026-12-12) | same as 40 columns |
| [GSCR6D](photos/gscr6d.jpg) | GSCR6A with every write 64 dots later (row r writes 170 - 8r dots before the 32-column picture) | rows 0-19 shifted, 20-23 unshifted (photographed 2026-12-12) | taken between 18 and 10 dots before the first picture dot, as in 40 columns |

- When $FF9F is taken (from GSCR2 and GSCR3 together; write positions from a cycle-level simulation whose dot timing
  matches the GPHASE measurements above): GSCR3's write of 0 lands 106 dots before the line's first picture dot and
  is taken; GSCR2's write lands 10 dots before it and is not taken for that line (the line shows the previous write).
  So $FF9F is taken once per line, between 106 and 10 dots before the first picture dot (1.79 MHz: 12 CPU cycles).
- GSCR6 (`gscr6.asm`) steps that write one CPU cycle (8 dots) per text row across the range: row 11's write, 18 dots
  before the first picture dot, is taken; row 12's, 10 dots before, is not. **$FF9F is taken between 18 and 10 dots
  before the line's first picture dot.** Measured: which rows are shifted (photo). From the simulation: where each
  row's write lands. Not resolved: the exact dot inside that 8-dot window.
- Other text widths (GSCR6A-C, same program with only $FF99 changed; write positions from the same simulation, whose
  per-mode horizontal phase matches the GPHASE measurements above): 80 columns takes $FF9F where 40 columns does.
  In 32 and 64 columns, where HBORD comes 64 dots earlier and the picture starts 64 dots later, every write was
  taken, the latest landing 50 dots before the first picture dot. So the take point follows the picture start, not
  /HS or HBORD. GSCR6D (the 32-column writes 64 dots later) pins it: **in both picture widths $FF9F is taken
  between 18 and 10 dots before the line's first picture dot.** Graphics modes not tested (assumed to follow the
  text mode of the same picture width).

## Undefined mode values and narrow graphics rows (measured 2026-12-17)

Stock CoCo 3, first GIME87, 1.79 MHz. Native graphics from physical $60000. Each program draws a test picture, and a
key press moves to the next step; the border colour names the step. One photo per step.

### $FF98 bit 6, $FF99 bit 7 and CRES = 11 (GUNDEF, GUNDEF2)

GUNDEF: every 256-byte page of picture memory starts with a 4-byte coloured mark, the rest black.

| Step | Border | $FF98 | $FF99 | GIME87 |
|---|---|---|---|---|
| 1 | red | $80 | $16 | 16 colours, 80 bytes a row: the reference |
| 2 | green | $80 | $17 | CRES = 11: picture area all black, no marks; border normal |
| 3 | blue | $80 | $15 | 4 colours: as expected |
| 4 | yellow | $80 | $14 | 2 colours: as expected |
| 5 | cyan | $C0 | $16 | the same as step 1: $FF98 bit 6 changes nothing |
| 6 | magenta | $80 | $02 | 16 colours, 16 bytes a row (HRES 000): each one-colour mark drawn as 4 short dashes (see GNARROW) |
| 7 | white | $C0 | $02 | the same as step 6: $FF98 bit 6 changes nothing |
| 8 | orange | $80 | $96 | the same as step 1: $FF99 bit 7 changes nothing |

GUNDEF2 (palette 0 orange, $FF98 $80): step 1 ($FF99 $16, red border) orange with the marks; step 2 ($17, green) orange
all over, no marks; step 3 ($17, blue border, palette 0 black and 1-15 white) black all over. **So CRES = 11 in native
graphics shows palette 0 over the whole picture area, whatever the data.** Not measured: what the GIME87 fetches from
memory in CRES = 11, and CRES = 11 in text modes.

Photos: GUNDEF steps [1](photos/gundef-step1.jpg), [2](photos/gundef-step2.jpg), [3](photos/gundef-step3.jpg), [4](photos/gundef-step4.jpg), [5](photos/gundef-step5.jpg), [6](photos/gundef-step6.jpg), [7](photos/gundef-step7.jpg), [8](photos/gundef-step8.jpg); GUNDEF2 steps [1](photos/gundef2-step1.jpg), [2](photos/gundef2-step2.jpg), [3](photos/gundef2-step3.jpg).
Programs: [`gundef.asm`](../programs/gundef.asm), [`gundef2.asm`](../programs/gundef2.asm).

### Narrow rows: HRES 000, 001 and the widths that are not powers of two (GNARROW, GNARROW2, GNARROW3)

Picture: lit bytes white, the rest black; $FF98 $83 (8 lines a row, 24 bands). Bands 0-15: band r has only byte r lit,
so a correct row length gives a staircase of 16 steps touching corner to corner. Band 16: byte 0 = $F0; band 17: byte
0 = $0F; band 18: every byte lit; band 19: bytes lit and black in turn.

| Program, step | Border | Mode | GIME87 |
|---|---|---|---|
| GNARROW 1 | red | HRES 000, 16 colours (16 bytes) | 16 steps, but each byte lit only in the left half of its space and the right half dark: the steps don't touch and band 18 is 16 dashes. Band 16 lights the first quarter of byte 0's space, band 17 the second |
| GNARROW 2, 3 | green, blue | HRES 000, 4 and 2 colours | as expected |
| GNARROW 4 | yellow | HRES 001, 16 colours (20 bytes) | 20 bytes shown a row, each in the left half of its space, but **each row starts 16 bytes after the previous one**, not 20 |
| GNARROW 5 | cyan | HRES 010, 16 colours | as expected |
| GNARROW2 1, 2 | red, green | HRES 001, 4 and 2 colours | 20 bytes shown a row, each row starting 16 bytes after the previous one; here each byte fills its whole space |
| GNARROW2 3-7 | blue, yellow, cyan, magenta, white | HRES 011 in 16, 4, 2 colours; HRES 111 in 16, 4 colours | as expected |
| GNARROW2 8 | orange | HRES 111, 2 colours (1280 dots) | 8 steps (bands 0, 2 ... 14), each about two bytes wide; band 16 ($F0) shows, band 17 ($0F) doesn't; bands 18 and 19 both solid |

GNARROW3 repeats GNARROW steps 1 and 4 with palette 0 orange: the dark half of each byte's space is orange (step 1 red
border, HRES 000; step 2 green border, HRES 001). **So in 16 colours, HRES 000 and 001 draw each byte's two pixels at
the width they have in HRES 010/011, followed by two pixels of palette 0; and HRES 001 advances 16 bytes a row in
every colour depth while showing 20.**

Photos: GNARROW steps [1](photos/gnarrow-step1.jpg), [2](photos/gnarrow-step2.jpg), [3](photos/gnarrow-step3.jpg), [4](photos/gnarrow-step4.jpg), [5](photos/gnarrow-step5.jpg); GNARROW2 steps [1](photos/gnarrow2-step1.jpg), [2](photos/gnarrow2-step2.jpg), [3](photos/gnarrow2-step3.jpg), [4](photos/gnarrow2-step4.jpg), [5](photos/gnarrow2-step5.jpg), [6](photos/gnarrow2-step6.jpg), [7](photos/gnarrow2-step7.jpg), [8](photos/gnarrow2-step8.jpg); GNARROW3 steps [1](photos/gnarrow3-step1.jpg), [2](photos/gnarrow3-step2.jpg).
Programs: [`gnarrow.asm`](../programs/gnarrow.asm), [`gnarrow2.asm`](../programs/gnarrow2.asm), [`gnarrow3.asm`](../programs/gnarrow3.asm).

## Palette register accesses show on the picture (measured 2026-12-18)

Stock CoCo 3, first GIME87. **While the CPU reads or writes a palette register ($FFB0-$FFBF), the picture shows that
palette entry's colour for about three quarters of a CPU cycle; on a write, the old colour first, then the new.** The
programs access a palette entry once a line at a time that moves one CPU cycle every few lines, so the marks form a
staircase.

| Program | What it does | GIME87 |
|---|---|---|
| GPALGAP | white picture (colour 1), palette 0 blue; CLR of palette 15 (black, unused) once a line; five modes, borders red, green, blue, yellow, cyan ($FF99 $1E, $1D, $14, $1A, $08) | black marks along two staircases in every mode; each mark a pair of dots side by side |
| GPALGAP2 | the same picture, palette 15 accessed one way only: STA, LDA, CLR in 256-pixel 2-colour (borders red, green, blue) and 320-pixel 16-colour (yellow, cyan, magenta) | one staircase of black marks; STA and LDA one mark a line, CLR two side by side: **every read and every write marks the picture** |
| GPALGAP3 | palette 0 itself (the colour every pixel uses): step 1 (red) set blue in the border and written white; step 2 (green) set white and read | step 1 a clean blue/white staircase; step 2 plain white: nothing visible |
| GPALGAP4 | step 1 (blue) read palette 15 holding green; 2 (magenta) write it with green; 3 (grey) write it yellow while it holds red; 4 (orange) read palette 8 holding cyan | green marks, green, red then yellow, cyan: **the mark is the accessed entry's colour; a write shows the old value, then the new** |
| GPALGAP5 | ruler: 256-pixel 2-colour stripes ($AA, one stripe pair = 4 dots); step 1 (red) 1.79 MHz write, 2 (blue) 1.79 MHz read, 3 (magenta) 0.89 MHz write, 4 (grey) 0.89 MHz read | read: 6.1-6.6 dots at 1.79 MHz, 11-12 at 0.89 MHz; 0.89 MHz write: old colour 5.8-6.7 dots, whole mark 12-13; 1.79 MHz write: about 6 dots, the change about 2.4 dots in |
| GPALGAP6 | 0.89 MHz, SYNC on every HBORD; palette 1 set white in the border, written yellow p cycles later | colour change at 94.1, 126.1 and 141.7 dots from the picture's left edge for p = 0, 2, 3 |
| GPALGAP7 | 0.89 MHz; the mark placed across the picture's left edge, and in native 32-column text and CoCo (VDG) text | no mark over the border; a mark across the edge is cut at the edge; the same width (about 12 dots) in graphics, native text and CoCo text |

Widths in GPALGAP5 and GPALGAP7 were measured by a script from colour runs across each mark in the photos, with one
staircase step (one CPU cycle: 8 dots at 1.79 MHz, 16 at 0.89 MHz) as the ruler. Not measured: where the mark starts
against E. GPALGAP7 was photographed again on 2026-12-19, each photo named with its step at the time:
[step 1](photos/gpalgap7-step1.jpg) and a [close-up of its left edge](photos/gpalgap7-step1-edge.jpg) (no green in the
border; the first mark starts exactly at the picture edge, narrower than the full marks), [step 2](photos/gpalgap7-step2.jpg)
(its restart's first mark also sits at the picture's left edge and looks narrower: seen, not measured),
[step 3](photos/gpalgap7-step3.jpg), [step 4](photos/gpalgap7-step4.jpg). The mark offset further right at the end of
the upper staircase is the test's two-cycle jump (no 1-cycle delay exists on a 6809), not the GIME.

Photos: GPALGAP steps [1](photos/gpalgap-step1.jpg), [2](photos/gpalgap-step2.jpg), [3](photos/gpalgap-step3.jpg), [4](photos/gpalgap-step4.jpg), [5](photos/gpalgap-step5.jpg); GPALGAP2 steps [1](photos/gpalgap2-step1.jpg), [2](photos/gpalgap2-step2.jpg), [3](photos/gpalgap2-step3.jpg), [4](photos/gpalgap2-step4.jpg), [5](photos/gpalgap2-step5.jpg), [6](photos/gpalgap2-step6.jpg); GPALGAP3 steps [1](photos/gpalgap3-step1.jpg), [2](photos/gpalgap3-step2.jpg);
GPALGAP4 steps [1](photos/gpalgap4-step1.jpg), [2](photos/gpalgap4-step2.jpg), [3](photos/gpalgap4-step3.jpg), [4](photos/gpalgap4-step4.jpg); GPALGAP5 steps [1](photos/gpalgap5-step1.jpg), [2](photos/gpalgap5-step2.jpg), [3](photos/gpalgap5-step3.jpg), [4](photos/gpalgap5-step4.jpg); [GPALGAP6](photos/gpalgap6.jpg) (close-up).
Programs: [`gpalgap.asm`](../programs/gpalgap.asm) to [`gpalgap7.asm`](../programs/gpalgap7.asm).

## MMU register readback (measured 2026-12-19, GMMU)

Program [`gmmu.asm`](../programs/gmmu.asm): writes eight values to $FFA8 (task 1, not the running task) and reads each
back two ways that leave different bytes on the data bus just before the read: `LDA $FFA8` (the byte before is $A8,
bits 7-6 = 10) and `LDA ,X` (the cycle before is the CPU's dead cycle). Interrupts off, 1.79 MHz; photos of the screen.

| Written | First CoCo 3: GIME87, Boomerang 2 MB board in 512K mode | Second CoCo 3: GIME87, Triad 2 MB board |
|---|---|---|
| $00, $3F, $15 | as written | as written |
| $40, $80, $C0 | $00 | as written |
| $FF | $3F | $FF |
| $EA | $2A | $EA |

Both read methods gave the same value on both machines, on every pass.

- **Bits 5-0 are stored and read back on both machines.**
- **Bits 7-6 do not float on either machine.** Floating bits would read back as 10 after `LDA $FFA8`; the first machine
  reads 00 every time, the second the value written.
- First machine: bits 7-6 read as 0. A Boomerang in 512K mode does not use them, so this is taken to be the GIME87's own
  readback; that the board stays off the data bus during these reads is not separately confirmed.
- Second machine: bits 7-6 read back as written. A 2 MB board such as the Triad uses them as its extra page bits; this
  result is the machine with that board, not the GIME87 alone.
- XRoar 1.13.1 (GIME 1987) returns bits 7-6 as 0, as the first machine does.

## Text blink follows the timer (measured 2026-12-23, GBLINK)

Native text with attributes: a character with attribute bit 7 set blinks. Program
[`gblink.asm`](../programs/gblink.asm), 0.89 MHz, on the first CoCo 3 (GIME87), 40-column text; repeated at 1.79 MHz
(`POKE &H3008,&HD9` between LOADM and EXEC). Its top line has the blink attribute; under it, software switches three
more lines every expiry, every 2 and every 4, to compare. Switch times read frame by frame from 30 frames/s videos of
the screen.

| Step | Timer | One expiry (n+1) | Blinking text changes every |
|---|---|---|---|
| 1 | 4095, line clock | 0.261 s | 0.523 s |
| 2 | 2047, line clock | 0.130 s | 0.261 s |
| 3 | 4095, line clock, timer interrupts off | 0.261 s | 0.522 s |
| 4 | 0 (stopped) | - | does not change |
| 5 | 4095, 279 ns clock | 1.14 ms | too fast for the video: see below |

- **The timer drives the blink: it changes on every second expiry**, so a full on-and-off takes four. There is no blink
  rate independent of the timer.
- **The timer interrupt does not have to be enabled** in $FF92 or $FF93.
- **With the timer at zero the blink stands still**, with the characters shown or hidden. Four stops from step 3 were
  recorded: three ended hidden, one shown.
- **Stopping the timer counts as one more expiry.** The program writes $FF95 = 0, then $FF94 = 0. Two of the four stops cut
  the shown half short (0.27 and 0.36 s instead of 0.52 s); counting one extra expiry at the write gives the state seen
  after all four. In four changes to another running value a non-zero write to $FF94 added none.
- **The same at 1.79 MHz:** 0.522, 0.260 and 0.520 s in steps 1 to 3, still in step 4 (four stops: three shown, one
  hidden), 9.70 and 9.72 Hz in step 5. One of those stops shows the extra expiry by itself: the text went off at the stop,
  at least 44 ms before the next expiry was due; the other three agree with it. Seven changes to another running value
  added none.
- Step 5: the text beats against the camera at 9.70 Hz. A change every second expiry would beat at 9.72 Hz (every
  expiry 10.87, every fourth 10.14), so the 279 ns clock behaves the same.
- Not tested: the second CoCo 3, or writing zero when the timer is already stopped.

## Emulators compared (files / their own runs)

| | Lines | Timer reload | Loses interrupts | Source |
|---|---|---|---|---|
| **GIME87 (reference)** | **263** | **n+1** | **no** | measured |
| XRoar (web build, coco3, 2026-12-10) | 263 | n+2 (its default 1986 GIME) | no | GTIMING in XRoar |
| MAME gime.cpp | | n+2 in effect (its 1987 flag is off) | no (returns and clears in one step) | source |

XRoar's built-in CoCo 3 profiles (coco3, coco3h, coco3p, coco3ph) all emulate the 1986 GIME (`vdg-type gime1986`, from
XRoar's source, 2026-12); a GIME87 comparison needs `-vdg-type gime1987` (XRoar's 1987 constants: timer n+1, /HS
72 dots, which match the measurements above). The XRoar row is the 1986 setting; XRoar comparisons from now on use gime1987.

## Practical notes
- BASIC leaves PIA0's field-sync interrupt on; PIA0's IRQA/IRQB share the CPU's /IRQ with the GIME. A program that
  polls the GIME should turn PIA0's interrupts off ($FF01/$FF03 bit 0) and read $FF00/$FF02 to clear the flags.
- In CoCo-compatible mode $FF9D supplies the top bits of the screen address: clearing it moves the text screen out of
  the top 64K.
- Writing $FFD9 with $5A has a meaning only on a GIME-Z or a replacement that copies its turbo (see
  [gimez](../gimez/README.md)); a GIME87 treats it as a plain 1.79 MHz select. GTIMING never writes $5A there.
