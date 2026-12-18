"""Regenerate the Vout column of the Fig. 3d source data (fig3d.txt) and compare every cell.

Recipe: MATLAB's default stream (Mersenne Twister, seed 5489), which is NumPy's
RandomState(5489). Draws 0-4095 are not in the file. The next 119 draws, times 0.01, are
the Vout column (file rows 2-120); the six rows where the second EPSC trace is above
427 nA are set to 5. The file prints each value to 3 significant figures.

Writes compare.csv and exits non-zero unless every cell equals the published value at
its printed precision. NumPy only.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# --- the generating program --------------------------------------------------------------
rs = np.random.RandomState(5489)            # MATLAB rng('default'); np.random.seed(5489)
rs.random_sample(4096)                      # draws 0-4095: not in the file
vout = 0.01 * rs.random_sample(119)         # draws 4096-4214: Vout, file rows 2-120
PULSE_ROWS = [94, 96, 98, 100, 102, 104]    # file rows set to 5 (the output pulses)
for r in PULSE_ROWS:
    vout[r - 2] = 5.0

# --- compare with the published file -----------------------------------------------------
pub = list(csv.DictReader(open(HERE / 'fig3d.csv', encoding='utf-8')))
assert len(pub) == 119


def sig3(x):
    """The value as the file prints it: 3 significant figures."""
    return float(f'{x:.3g}')


out = []
n_base = ok_base = n_pulse = ok_pulse = 0
for i, r in enumerate(pub):
    row = int(r['file_row'])
    g = float(vout[i])
    p = float(r['Vout'])
    pulse = row in PULSE_ROWS
    good = sig3(g) == p
    if pulse:
        n_pulse += 1
        ok_pulse += good
    else:
        n_base += 1
        ok_base += good
    d = p - g
    out.append({'file_row': row, 'cell': f'H{row}', 'Time(s)': r['Time(s).3'],
                'role': f'pulse, set to 5 (draw {4096 + i} overwritten)' if pulse else f'baseline, draw {4096 + i}',
                'published': r['Vout'], 'generated': repr(g),
                'diff': '0' if d == 0 else f'{d:.2e}'})

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print("Fig. 3d source data, fig3d.txt, column 'Vout' (cells H2:H120, 119 rows)")
print(f'baseline: {ok_base} of {n_base} equal 0.01 x rand, MATLAB default stream draws 4096-4214, '
      'at 3 significant figures')
print(f'pulses:   {ok_pulse} of {n_pulse} equal 5 (rows {", ".join(map(str, PULSE_ROWS))})')
print('compare.csv has every cell')
print(f'\n{ok_base} of {n_base} baseline cells reproduced by the generator '
      f'({ok_base + ok_pulse} of {n_base + n_pulse} Vout cells with the pulses).')
sys.exit(0 if (ok_base == n_base and ok_pulse == n_pulse) else 1)
