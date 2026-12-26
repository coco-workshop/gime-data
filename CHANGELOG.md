# Changelog

All notable changes to gime-data. Versions follow vMAJOR.MINOR.PATCH.

## Unreleased

- GIME87, /HS phase by mode: the graphics rows of the table are marked as measured with 2 colours; with more colours the
  phase follows the width of a dot, as Luc Dion measured (gime-measurements, section 3).
- GIME87: the blink of text with the blink attribute follows the timer, changing on every second expiry (GBLINK), measured
  on the first stock CoCo 3; program `programs/gblink.asm`.
- Line length: the dot clock named beside the 912 dots corrected to 14.318 MHz (was 28.636 MHz). The measured times are
  unchanged.
- GIME87: MMU register readback (GMMU), measured on both stock CoCo 3s; program `programs/gmmu.asm`.
- GIME-Z page: the measurements were taken with GIME-Z firmware 1.0.1.
- GPALGAP7 photos, retaken 2026-12-19 and named by step: steps 1-4 and a close-up of step 1's left edge.
- Photos retaken 2026-12-19 with the room dark, to remove reflections and moiré: GUNDEF steps 1-8, GUNDEF2 step 3,
  GNARROW steps 1-5, GNARROW2 steps 1-8, GNARROW3 steps 1-2, GPALGAP2 step 6 (first GIME87); GCOCO (now round 06)
  and GRACEX setting 1 (second GIME87).
- Text-screen photos re-cropped with a black margin, so the first and last rows are not at the picture's edge.

- Photos of GRASTER, GRASTER2 and GSCR1 to GSCR6D, retaken 2026-12-19 on the first GIME87; GRASTER2's line where
  the mode changes shows a white tick past the picture's right edge (seen, not measured).

- GIME87 undefined mode values (GUNDEF, GUNDEF2), narrow graphics rows (GNARROW to GNARROW3) and palette-access
  marks (GPALGAP to GPALGAP7): results, programs and photos.

- Photos of the test screens (33), cropped to the screen: GTIMING, GWIDE, GRACE, GCOCO, GCOCOS, GWIDES, GRACEX (all
  nine settings), GKEY, GTIMW and GVPOS on the first GIME87; GTIMING, GRACEB, GCOCO, GVPOS and GRACEX on the second;
  GZIO on the GIME-Z and a GIME87. Linked from the sections they support.

- A second GIME87: GTIMING, GRACEB, GVPOS, GCOCO and GRACEX give the same results as the first chip, within the
  analyser's sample step; its GCOCO and GRACEX captures added.

- GVPOS: picture position between /FS falls at 60 and 50 Hz; sampled at a fixed point in the line (SYNC on HBORD),
  at two points, so the counts no longer move by one line between runs.

- GLPR: LPR 111 in native graphics repeats picture row 0 over the whole picture.

- GKEY (keyboard interrupt flag is edge-latched) and GTIMW (timer response to writes, 16-bit stores and zero).

- Data bus during a $FF92 read (the flag reaches the bus mid-read); /FIRQ fall and release against E.

- GRACEX: FIRQ ($FF93), VBORD and the timer stepped-read results, their phases against E, and the read-loss window
  narrowed to closing between 36 and 74 ns after the read's E fall; /IRQ release after a read (56-60 ns).

- GIME87 at 0.89 MHz (GCOCOS, GWIDES): mode phases and counts; where the $FF92 read-loss window lies.

First version, moved from the coco-workshop working notes into a public repository.

- GIME87 measurements (stock CoCo 3, 2026-12-10 to 2026-12-13): interrupt, sync and frame timing; native modes and
  LPF; video widths; FIRQ; horizontal phase per video mode; scroll and screen-start registers mid-frame; 50 Hz;
  lost HBORDs on $FF92 reads; CoCo-mode phase for all eight HRES values (GCOCO, new).
- GIME-Z turbo measurements (Athena, 2026-11-27 and 2026-12-12).
- Test programs (GTIMING, GRASTER, GPHASE, GRASTER2, GSCR1-6D, GWIDE, GRACE, GRACEB, GCOCO, GZIO) with a
  Python builder; analysis scripts; logic-analyser captures.
