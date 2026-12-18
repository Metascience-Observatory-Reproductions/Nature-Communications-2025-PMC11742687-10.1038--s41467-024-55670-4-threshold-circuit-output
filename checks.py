"""Consistency checks on the Fig. 3d source data (fig3d.csv) that need no generator.

Prints numbered observations. Reads fig3d.csv, figure_comparison.csv (from make_overlays.py)
and screen/other_source_data_files.csv (the rngdetect screen of the other 41 files).
"""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
THRESHOLD_NA = 427   # "An activation threshold current of 427 nA" (Results)

rows = list(csv.DictReader(open(HERE / 'fig3d.csv', encoding='utf-8')))
tr1 = [(int(r['file_row']), r['Time(s)'], float(r['EPSC(nA)'])) for r in rows if r['Time(s)']]
tr2 = [(int(r['file_row']), r['Time(s).2'], float(r['EPSC(nA).2'])) for r in rows if r['Time(s).2']]
vt = [r['Time(s).3'] for r in rows]
vtext = [r['Vout'] for r in rows]
v = np.array([float(x) for x in vtext])
vrow = [int(r['file_row']) for r in rows]
pulse = v == 5
base = v[~pulse]

n = 0


def obs(text):
    global n
    n += 1
    print(f'{n}. {text}')


# 1. the baseline values
btext = list(np.array(vtext)[~pulse])
sig = [len(x.upper().split('E')[0].replace('.', '').lstrip('0')) for x in btext]
small = [x for x in btext if float(x) < 0.001]
small_e = sum('E' in x.upper() for x in small)
big_e = sum('E' in x.upper() for x in btext if float(x) >= 0.001)
obs(f'Vout has {len(v)} cells (rows 2-120). {pulse.sum()} are exactly 5; the other {len(base)} lie between '
    f'{base.min():g} and {base.max():g} V, mean {base.mean():.5f} V, SD {base.std(ddof=1):.5f} V '
    f'(a uniform distribution on 0-0.01 V has mean 0.005 and SD {0.01 / np.sqrt(12):.5f}). '
    f'No baseline value is negative and none reaches 0.01 V. Each is printed with at most 3 significant '
    f'figures ({sum(s == 3 for s in sig)} with 3 digits, {sum(s < 3 for s in sig)} with fewer, e.g. "{[x for x, k in zip(btext, sig) if k < 3][0]}"). '
    f'{small_e} of the {len(small)} values below 0.001 are written in E notation (e.g. "{vtext[1]}"), and '
    f'{big_e} of the others.')

# 2. the pulses and the 427 nA threshold
above1 = [(r, t, e) for r, t, e in tr1 if e > THRESHOLD_NA]
above2 = [(r, t, e) for r, t, e in tr2 if e > THRESHOLD_NA]
pulse_times = [vt[i] for i in range(len(v)) if pulse[i]]
pulse_rows = [vrow[i] for i in range(len(v)) if pulse[i]]
obs(f'The 5 V cells are in rows {", ".join(map(str, pulse_rows))}, at times {", ".join(pulse_times)} s. '
    f'These are exactly the times of the {len(above2)} samples of the second EPSC trace above '
    f'{THRESHOLD_NA} nA ({", ".join(f"{e:.2f}" for _, _, e in above2)} nA): '
    f'{"match" if [t for _, t, _ in above2] == pulse_times else "MISMATCH"}. '
    f'The first trace never exceeds {THRESHOLD_NA} nA (maximum {max(e for _, _, e in tr1):.2f} nA; '
    f'{len(above1)} samples above), and Vout has no pulse there.')

# 3. spike tops and stimuli
def tops(tr):
    return [e for i, (_, _, e) in enumerate(tr[1:-1], 1) if e > 150 and e > tr[i - 1][2] and e > tr[i + 1][2]]


neg1 = [e for _, _, e in tr1 if e < 0]
neg2 = [e for _, _, e in tr2 if e < 0]
obs(f'Each EPSC trace has 7 negative samples (the stimulus spikes: {len(neg1)} in the first, from '
    f'{min(neg1):.2f} to {max(neg1):.2f} nA; {len(neg2)} in the second, {min(neg2):.5f} to {max(neg2):.5f} nA) '
    f'and 7 spike tops (first: {", ".join(f"{e:.2f}" for e in tops(tr1))}; second: '
    f'{", ".join(f"{e:.2f}" for e in tops(tr2))} nA). In the second trace the first top is below '
    f'{THRESHOLD_NA} nA and the next six are above, matching the six pulses.')

# 4. pulse width in the file
gaps = []
for i in np.where(pulse)[0]:
    gaps.append((float(vt[i]) - float(vt[i - 1]), float(vt[i + 1]) - float(vt[i])))
nb = all(not pulse[i - 1] and not pulse[i + 1] for i in np.where(pulse)[0])
obs(f'Each pulse is a single row: the rows before and after every 5 V cell are baseline values '
    f'({"all" if nb else "NOT all"}), {min(min(g) for g in gaps):.4f}-{max(max(g) for g in gaps):.4f} s away. '
    'The Results describe "voltage pulses with 110 ms width".')

# 5. the Vout time column
t1 = [t for _, t, _ in tr1]
t2 = [t for _, t, _ in tr2]
i2 = vt.index(t2[0])
mid = vt[len(t1):i2]
tail = vt[i2 + len(t2):]
d = np.diff([float(x) for x in vt])
obs(f'The Vout time column has {len(vt)} rows: rows 2-{1 + len(t1)} equal the first trace\'s {len(t1)} times '
    f'({"yes" if vt[:len(t1)] == t1 else "NO"}); rows {2 + len(t1)}-{1 + i2} ({len(mid)} times, '
    f'{mid[0]}-{mid[-1]} s) are in neither EPSC column; rows {2 + i2}-{1 + i2 + len(t2)} equal the second '
    f'trace\'s {len(t2)} times ({"yes" if vt[i2:i2 + len(t2)] == t2 else "NO"}); rows {2 + i2 + len(t2)}-120 '
    f'({len(tail)} times, {tail[0]}-{tail[-1]} s) come after it. Steps are {np.round(d[0], 4)} s at the start, '
    f'{np.round(np.median(d[60:]), 4)} s later, with one {d.min():.5f} s step (11.27303 to 11.30746 s) that the '
    'second trace\'s time column also has.')

# 6. the figure
fc = list(csv.DictReader(open(HERE / 'figure_comparison.csv', encoding='utf-8')))
parts = '; '.join(f'{c["element"]}: {c["agree"]} of {c["measured"]} ({c["tolerance"]})' for c in fc)
obs('Published Fig. 3d (raster, calibrated on its own tick marks) against the file, from '
    f'figure_comparison.csv: {parts}. The panel plots the file\'s values; its x axis is broken between '
    'about 8.0 and 9.9 s and ends at 12 s, so Vout rows 2-12 (before 6 s), 47-77 (in the break) and 113-120 (after 12 s) are not shown. A 0-0.01 V '
    'baseline is thinner than the 0 V axis line on a 0-6 V scale, so the figure cannot show it.')

# 7. the other source-data files
sc = list(csv.DictReader(open(HERE / 'screen' / 'other_source_data_files.csv', encoding='utf-8')))
hits = [s for s in sc if s['hits'] not in ('0', '')]
obs(f'The other {len(sc)} files of the source-data archive were screened with rngdetect {sc[0]["rngdetect_version"]} '
    f'({int(sc[0]["index_streams"]):,} streams from {int(sc[0]["index_seeds"]):,} seeds, passes {sc[0]["passes"]}): '
    f'{sum(int(s["sequences_tested"]) for s in sc)} '
    f'columns tested, {len(hits)} file(s) with a hit'
    + (': ' + ', '.join(s['file'] for s in hits) if hits else '') + ' (screen/other_source_data_files.csv).')
