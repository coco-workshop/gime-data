# gime-data

This repository holds measured timing data for the **GIME**, the video and memory chip of the Tandy Color Computer 3.
It is shared by coco-workshop projects and is open to anyone else. The data comes from logic-analyser captures and
on-screen counts taken on real machines, together with the test programs that produced them and the scripts that
measure the captures.

Use it if your work depends on exactly when the GIME does things. Examples:

- raster effects, music timers and frame pacing in games and demos;
- emulator accuracy checks;
- GIME replacements and FPGA cores;
- tools that detect GIME revisions or CPU speed.

Every value says where it came from:

| Label | Meaning |
|---|---|
| **measured** | Taken on real hardware, with the date, the machine and the method |
| **files** | Read from a named source (an emulator's source code, a datasheet, a register reference) |
| **to measure** | Not known yet |

Nothing here is a guess presented as a measurement. When a result rests on fewer samples, or on a calculation instead
of a capture, the text says so.

## What's here

| Folder | Contents |
|---|---|
| [`gime87/`](gime87/README.md) | **GIME87** (1987 GIME) on a stock CoCo 3: interrupts, sync, frame, horizontal phase, scroll registers, 50 Hz, lost interrupts. The main reference. |
| [`gimez/`](gimez/README.md) | **GIME-Z** turbo timing: the CPU cycle length in turbo, and whether ROM, PIA and cartridge cycles are slowed. |
| [`programs/`](programs/README.md) | The 6809 test programs that made the measurements, a Python builder for `.BIN` files and a disk image, and analyser connections. |
| [`analysis/`](analysis/) | Python scripts (numpy) that measure the captures. Every number in the READMEs can be reproduced from them. |
| [`captures/`](captures/) | Logic-analyser captures in sigrok `.sr` format (24 MHz, 8 channels; open them in PulseView). |

## The machines

- **GIME87 measurements:** a stock Tandy CoCo 3 (26-3334 board) with its original GIME87, an HD6309 in 6809 mode on a
  DAT board in the CPU socket, and a FujiNet cartridge. None of these sits in the path of /IRQ or the GIME's timing.
  The CPU only runs the test program.
- **GIME-Z measurements:** an Athena (CoCo 3 replica board) with a GIME-Z and a 2 MB SRAM board.
- **Instruments:** HiLetgo 8-channel 24 MHz logic analyser with sigrok-cli (41.7 ns per sample); Siglent SDS1104X-E
  oscilloscope (2 ns per sample) for the GIME-Z memory cycles; an RGB2HDMI for the photographed tests. Selected photos of the
  test screens are in `gime87/photos/` and `gimez/photos/`, cropped to the screen and squared up, one per test or
  setting, linked from the section they support. They are phone photos of a monitor, so they show moire; the
  figures in the text are what was read from them. GRASTER, GRASTER2 and the scroll tests (GSCR) were
  photographed again on 2026-12-19, each photo named at the time, because the first photos could not be matched to
  their tests with certainty.

## Quick reference: GIME87, 60 Hz

The values below are all **measured**. The details, the conditions and the exceptions are in
[gime87/README.md](gime87/README.md).

| Item | Value |
|---|---|
| Line | 63.71 us (912 dots of 14.318 MHz) |
| Frame | 263 lines in every mode and line count (LPF), at 60 Hz |
| /HS low | 5.04 us (72 dots) |
| /FS low | 4 lines |
| HBORD | /IRQ falls 11.17 us (160 dots) before /HS falls. For 320/640-pixel widths (HRES bit 0 set, native modes) it is 6.70 us (96 dots). |
| VBORD | /IRQ falls 28 lines before /FS (192-line picture); 200 lines: 23; 225 lines: 12 |
| Timer | Reload n+1 (n+2 on the 1986 GIME). Line clock ticks on the /HS fall; fast clock 279.4 ns. |
| HBORD / VBORD in $FF92 | Act as levels (in the border). Enabling one inside the border fires at once. The timer is an event. |
| Horizontal phase | /HS, HBORD and the picture move against the CPU clock by 2-dot steps with the video mode. /FS and VBORD do not. |
| $FF9F horizontal offset | Taken once per line, between 18 and 10 dots before the line's first picture dot |
| $FF9D/$FF9E screen start, $FF9C fine scroll | Taken once per frame |
| 50 Hz bit | 314 lines a frame; picture starts at line 70-71 and ends at 262 after /FS (192 lines; 200: 66-67 to 267; 225: 53-54 to 278; the picture starts partway through a line); VBORD 52 / 47 / 36 lines before /FS. Also works in CoCo mode. |
| Lost interrupts | A $FF92 or $FF93 read clears a flag set in a short window around its end without returning it, and /IRQ never falls for it. The window opens between 104 ns before the read's E fall and 36 ns after it, and closes between 36 and 74 ns after. HBORD lands in it in some modes (for example any CoCo-mode HRES 100-111 at 1.79 MHz); VBORD and the timer did not in any setting tried. |

Two GIME87s measured (2026-12-15): the same results within the analyser's 41.7 ns sample step ([gime87/README.md](gime87/README.md#a-second-gime87-measured-2026-12-15)).
The 1986 GIME is not measured here; where emulators model it, [gime87/README.md](gime87/README.md) compares them.

## Reproducing a measurement

1. Build the programs: `python3 programs/build.py GIMETEST.DSK` (only Python 3 needed), then copy the disk to your
   CoCo (FujiNet, a floppy, or a drive emulator).
2. Connect the analyser as in [programs/README.md](programs/README.md#logic-analyser-connections). Run the program,
   for example `LOADM"GTIMING":EXEC`, and capture with sigrok-cli.
3. Measure with the matching script, from the repository root:
   - `python3 analysis/analyse.py captures/gtrig-*.sr captures/count-phase-*.sr`: GTIMING (line, frame, HBORD,
     VBORD, timer, E/Q);
   - `python3 analysis/phase.py captures/gphase-1.sr`: horizontal phase per video mode (GPHASE, GRASTER, GRASTER2);
   - `python3 analysis/gwide_analyse.py captures/gwide.sr`: per-setting frame, HBORD, VBORD and E phase (GWIDE,
     GCOCO).
   - `python3 analysis/gracex_analyse.py captures/gracex.sr`: VBORD and timer interrupt phases against E (GRACEX).

   The scripts need numpy. Run them on the files in `captures/` to check the published numbers, or on your own
   captures to compare another machine.

### Captures

| File | Program | Contents |
|---|---|---|
| `gtrig-089mhz.sr`, `gtrig-179mhz.sr` | GTIMING | HBORD, VBORD and fast-timer phases at 0.89 / 1.79 MHz |
| `count-phase-089mhz.sr`, `count-phase-179mhz-vbord.sr`, `count-phase-hs-irq.sr` | GTIMING | The counting phase (HBORD + line-clock timer) |
| `native-modes-a.sr`, `native-modes-b.sr` | GTIMING | The four $FF99 LPF settings in native mode |
| `widths.sr` | GTIMING | The video widths (HRES) |
| `graster-1.sr`, `graster-2.sr` | GRASTER | Mid-line palette staircase |
| `gphase-1.sr`, `gphase-2.sr` | GPHASE | Every video mode in turn |
| `graster2-1.sr`, `graster2-2.sr` | GRASTER2 | Mode switch mid-frame |
| `gwide.sr` | GWIDE | Settings 2-17: native widths, CoCo mode, 50 Hz |
| `gcoco.sr` | GCOCO | CoCo mode with $FF99 HRES 001-111 |
| `gwides.sr`, `gcocos.sr` | GWIDES, GCOCOS | GWIDE and GCOCO at 0.89 MHz (settings 2-17 / 2-8) |
| `gracex.sr` | GRACEX | Calibration: where VBORD and timer interrupts land against E |
| `gwide_db4.sr`, `gracex_firq.sr` | GWIDE, GRACEX | Channels D4 / D5 on data bit 4 and /FIRQ instead of /HS and /FS |
| `coco3-2-gcoco.sr`, `coco3-2-gracex.sr` | GCOCO, GRACEX | The same on a second GIME87 (HRES 000-111; calibration) |

## Adding to it

New measurements are welcome, from any machine. Follow these rules for each one:

- say who measured it, when, on what hardware, and how (instrument, sample rate, program);
- label each value **measured**, **files** or **to measure**;
- add the program source to `programs/` and the capture to `captures/` when there is one;
- say what was *not* covered (modes not tried, sample sizes, one-sample resolution).

Implementation notes for a particular GIME replacement or emulator belong in that project, not here. Only
measurements of real chips and comparisons against them go here.

## Versions

The version is in [`VERSION`](VERSION) (vMAJOR.MINOR.PATCH); changes are listed in [`CHANGELOG.md`](CHANGELOG.md).

## License

GPL-3.0-or-later for the programs and scripts, CC BY-SA 4.0 for the documentation and the captures. See
[LICENSING.md](LICENSING.md). The measured facts themselves are free to use.
