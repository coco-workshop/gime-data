#!/usr/bin/env python3
"""When does a $FF92 read clear the flag? /IRQ rises when a read clears the last pending flag: measure each /IRQ rise
that comes less than 400 ns after the E fall of a read cycle (R/W high), in any capture with GTIMING's channels.
usage: irq_release.py capture.sr [...]     (needs numpy)   Copyright (c) 2026 Daniel Spears. GPL-3.0-or-later.
"""
import zipfile, re, collections, numpy as np, sys
for fn in sys.argv[1:]:
    z = zipfile.ZipFile(fn)
    parts = sorted((n for n in z.namelist() if n.startswith('logic-1')), key=lambda s: int(s.split('-')[-1]))
    d = np.frombuffer(b''.join(z.read(n) for n in parts), dtype=np.uint8)
    sr = float(re.search(r'samplerate=([0-9.]+) MHz', z.read('metadata').decode()).group(1)); ns = 1000 / sr
    E, Q, RW, I = [(d >> i) & 1 for i in range(4)]
    def ed(x, v): return np.flatnonzero(np.diff(x.astype(np.int8)) == v) + 1
    rI, fE = ed(I, 1), ed(E, -1)
    prev = fE[np.maximum(np.searchsorted(fE, rI) - 1, 0)]
    a = (rI - prev) * ns
    sel = a[(RW[np.maximum(prev - 2, 0)] == 1) & (a < 400)]
    print(f'{fn}: {len(sel)} /IRQ rises, mean {sel.mean():.1f} ns after the read\'s E fall,',
          collections.Counter(np.round(sel).astype(int)).most_common(4))
