#!/usr/bin/env python3
"""Measure a GRACEX calibration capture (sigrok .sr; channels as GTIMING): for each marker-A window (configurations
2-9 in order: VBORD 1.79 / 0.89 MHz, timer 1.79 MHz reload 399 / 400, timer 0.89 MHz reload 399-402), where each /IRQ
fall lands after the previous E fall. In the free-running calibration a reload with an odd tick count alternates
between phases; the sweeps restart the timer, so each sweep sees one of them (see gime87/README.md).
usage: gracex_analyse.py captures/gracex.sr     (needs numpy)
Copyright (c) 2026 Daniel Spears. GPL-3.0-or-later.
"""
import zipfile, re, collections, numpy as np, sys
z = zipfile.ZipFile(sys.argv[1])
parts = sorted((n for n in z.namelist() if n.startswith('logic-1')), key=lambda s: int(s.split('-')[-1]))
d = np.frombuffer(b''.join(z.read(n) for n in parts), dtype=np.uint8)
sr = float(re.search(r'samplerate=([0-9.]+) MHz', z.read('metadata').decode()).group(1)); ns = 1000 / sr
E, Q, RW, I, H, F, MA, MB = [(d >> i) & 1 for i in range(8)]
def ed(x, v): return np.flatnonzero(np.diff(x.astype(np.int8)) == v) + 1
fI, rMA, fMA, fE = ed(I, -1), ed(MA, 1), ed(MA, -1), ed(E, -1)
NAMES = ['VBORD 1.79', 'VBORD 0.89', 'timer 1.79 R399', 'timer 1.79 R400', 'timer 0.89 R399', 'timer 0.89 R400',
         'timer 0.89 R401', 'timer 0.89 R402']
print(f'{len(d) / sr / 1e6:.2f} s, marker-A windows {len(rMA)} (sample {ns:.1f} ns)')
for k, a0 in enumerate(rMA[:8]):
    j = np.searchsorted(fMA, a0)
    if j >= len(fMA): break
    a1 = fMA[j]
    irq = fI[(fI > a0) & (fI < a1)]
    prev = fE[np.searchsorted(fE, irq) - 1]
    per = np.median(np.diff(fE[(fE > a0) & (fE < a1)])) * ns
    after = (irq - prev) * ns
    c = collections.Counter(np.round(after).astype(int)).most_common(4)
    print(f'{k + 2} {NAMES[k]:16s} E period {per:5.0f} ns, {len(irq):2d} /IRQ falls; ns after the previous E fall: {c}')
