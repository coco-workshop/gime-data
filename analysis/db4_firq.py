#!/usr/bin/env python3
"""Captures with D4 = data bus bit 4 (6809 pin 27) and D5 = /FIRQ (6809 pin 4) instead of /HS and /FS:
  gwide_db4.sr   (GWIDE): in read cycles that /IRQ falls inside, how long after the /IRQ fall data bit 4 (the HBORD
                 flag in $FF92) rises, before that cycle's E fall;
  gracex_firq.sr (GRACEX): where /FIRQ falls and rises against E in configuration 1 (HBORD via $FF93).
usage: db4_firq.py captures/gwide_db4.sr captures/gracex_firq.sr     (needs numpy)
Copyright (c) 2026 Daniel Spears. GPL-3.0-or-later.
"""
import zipfile, re, collections, numpy as np, sys
def load(fn):
    z = zipfile.ZipFile(fn)
    parts = sorted((n for n in z.namelist() if n.startswith('logic-1')), key=lambda s: int(s.split('-')[-1]))
    d = np.frombuffer(b''.join(z.read(n) for n in parts), dtype=np.uint8)
    sr = float(re.search(r'samplerate=([0-9.]+) MHz', z.read('metadata').decode()).group(1))
    return [(d >> i) & 1 for i in range(8)], 1000 / sr, len(d) / sr / 1e6
def ed(x, v): return np.flatnonzero(np.diff(x.astype(np.int8)) == v) + 1
def C(v): return collections.Counter(np.round(v).astype(int)).most_common(4)
(E, Q, RW, I, DB, FQ, MA, MB), ns, secs = load(sys.argv[1])
fI, rDB, fE, rMA, fMA = ed(I, -1), ed(DB, 1), ed(E, -1), ed(MA, 1), ed(MA, -1)
print(f'{sys.argv[1]}: {secs:.2f} s')
for k, a0 in enumerate(rMA):
    j = np.searchsorted(fMA, a0)
    if j >= len(fMA): break
    irq = fI[(fI > a0) & (fI < fMA[j])]
    prv, nxt = fE[np.searchsorted(fE, irq) - 1], fE[np.searchsorted(fE, irq)]
    dl = [(rDB[(rDB > x) & (rDB < e)][0] - x) * ns for x, e in zip(irq, nxt) if ((rDB > x) & (rDB < e)).any()]
    print(f'  window {k}: {len(irq)} /IRQ falls, {((irq - prv) * ns).mean():.0f} ns after the E fall; '
          f'data bit 4 rises before the next E fall in {len(dl)}: ns after /IRQ {C(dl)}')
(E, Q, RW, I, DB, FQ, MA, MB), ns, secs = load(sys.argv[2])
fF, rF, fE, fMA = ed(FQ, -1), ed(FQ, 1), ed(E, -1), ed(MA, -1)
x = fF[fF > fMA[-1]]; r = rF[rF > fMA[-1]]
j = np.searchsorted(fE, x); a = (x - fE[j - 1]) * ns; b = (x - fE[np.minimum(j, len(fE) - 1)]) * ns
s = np.where(np.abs(a) < np.abs(b), a, b)
pr = (r - fE[np.searchsorted(fE, r) - 1]) * ns; pr = pr[pr < 400]
print(f'{sys.argv[2]}: {secs:.2f} s; /FIRQ falls {len(x)}: nearest E fall, ns (negative = before) mean {s.mean():.1f} {C(s)}')
print(f'  /FIRQ rises after a read {len(pr)}: ns after the E fall, mean {pr.mean():.1f} {C(pr)}')
