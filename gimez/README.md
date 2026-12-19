# GIME-Z timing: turbo, measured

Reference for turbo timing: GIME-X/GIME-Z only (a GIME87 has no turbo). Started 2026-12-11. Same rule as
[gime87](../gime87/README.md): every value
says where it came from (**measured** with date, **files**, or **to measure**).

## Source data

All GIME-Z measurements on this page were taken with GIME-Z firmware version 1.0.1 (owner, 2026-12-19). A later firmware
may change them.

Scope captures by Daniel Spears, 2026-11-27, Athena (CoCo 3 replica) with a GIME-Z and a 2 MB SRAM board, Siglent
SDS1104X-E, 2 ns per sample, 1.4 us per shot, BASIC prompt idle, triggered on writes. Channels: /RAS, /CAS, /WE0,
Z0, D0, bank lines; no E or Q. (The scope files are kept with that memory board's project, not in this repository.)

## Turbo (`POKE 65497,&H5A`)

| Item | Value | Source |
|---|---|---|
| /RAS period | 174-176 ns, every /RAS on one grid in all three turbo shots (`gimez_bank_turbo`, `gimez_w_address_turbo`, `gimez_w_data_turbo`) | measured 2026-11-27, edges read 2026-12-11 |
| Skipped /RAS | one 350 ns gap in each of two shots: a slot left out, still on the 175 ns grid | measured 2026-11-27 |
| CPU cycle | 349 ns (two /RAS per CPU cycle) = 10 master clocks (28.636 MHz) = 2.864 MHz | from the /RAS grid |
| Cycle length constant? | no stretched cycle seen in about 12 CPU cycles | measured, small sample |
| Speed check | stopwatch, `FOR I=1 TO 20000:NEXT`: normal 37.83 s, fast 18.89 s, turbo 11.57 s (3.27x normal; ideal 3.20x, within stopwatch error; stretched cycles would give less than 3.20x) | measured 2026-11-27 |
| E and Q in turbo | not captured | to measure (fallback, below) |

Normal speed from the same set: /RAS period 276-282 ns (8 master clocks = 279 ns).

## Summary

Every turbo CPU cycle has the same length, 10 master clocks (349 ns). Based on the /RAS grid and the stopwatch above,
and GZIO below; the scope sample is small (about 12 cycles, BASIC idle).

## Motherboard cycles in turbo (measured 2026-12-12)

The GIME-Z does not slow ROM, PIA or cartridge cycles in turbo: every turbo cycle has the same length. Measured with
GZIO ([`programs/gzio.asm`](../programs/gzio.asm)) on the Athena with the GIME-Z: loop passes over 4 frames, each
pass 16 reads of one target, hex counts.

| Target | 1.79 MHz | Turbo |
|---|---|---|
| RAM ($3800) | $05EE | $097D |
| Internal ROM ($8000, ROM mode) | $05EE | $097D |
| Cartridge /CTS ($C000) | $05EE | $097D |
| PIA0 ($FF00) | $05EE | $097D |

$097D is what a fixed 10-master-clock (349 ns) cycle gives (cycle-level simulation of the same program). A 1.79 MHz-length
cycle on the ROM, cartridge and PIA rows would have given about $0880, a 0.89 MHz-length one about $0690. Whether the
parts keep up at that speed is up to the software. Not measured: whether a stock CoCo 3's ROM and PIAs read correctly at that speed (the test counts
time, not data). The same program on a stock CoCo 3 (GIME87) gave $05EE everywhere: a GIME87 has no turbo and treats
the $5A write as a plain 1.79 MHz select.

Photos of the screen: [GZIO on the GIME-Z](photos/gzio-gimez.jpg), [GZIO on a stock CoCo 3 (GIME87)](photos/gzio-gime87.jpg).

## Fallback measurement (only if needed)

If anything casts doubt on the fixed-length turbo cycle (a turbo program behaving differently on a GIME replacement and the GIME-Z,
or the next time the GIME-Z is in the Athena for another reason): scope on E (and Q), trigger on E falling in turbo,
long record at 2 ns per sample or better, with a program running (not the idle prompt), plus one capture with a
graphics mode on screen. Check every E period. The 24 MHz logic analyser is too coarse for this (41.7 ns steps).
