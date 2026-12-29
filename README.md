# Reproducing data in "Multidimensional free shape-morphing flexible neuromorphic devices with regulation at arbitrary points" with a random number generator

**Summary**

- The Source Data file for Fig. 3d (`fig3d.txt`) gives the output voltage `Vout` of the paper's threshold-triggering circuit: 119 rows. 113 of them, the whole 0 V baseline, are equal to `0.01 × rand` from MATLAB's default random stream (`rng('default')`, Mersenne Twister seed 5489), draws 4096–4214 in file order, printed to 3 significant figures. The other 6 cells are exactly `5`.
- The six `5` cells sit at the stream positions they would have had, so the generator's draws there were overwritten. They are at exactly the six times where the file's second EPSC trace is above the paper's 427 nA threshold.
- The paper presents the trace as the measured output of a circuit built from an LM393 comparator and an NE555 timer (Results; Supplementary Note 3). The response to reviewers says the authors "observed the voltage changes at the circuit output". The article does not say that the trace was simulated or that noise was added.
- The published Fig. 3d plots the file's values: all 6 pulses, all 14 EPSC spike tops and all 59 measurable baseline points agree with the panel. On the panel's 0–6 V axis a 0–0.01 V baseline cannot be told apart from 0 V.

## Paper

Jiaqi Liu, Chengpeng Jiang, Qianbo Yu, Yao Ni, Cunjiang Yu and Wentao Xu, "Multidimensional free shape-morphing flexible neuromorphic devices with regulation at arbitrary points", *Nature Communications* 16, article 756 (2025). DOI: [10.1038/s41467-024-55670-4](https://doi.org/10.1038/s41467-024-55670-4). Europe PMC: [PMC11742687](https://europepmc.org/article/PMC/PMC11742687).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at https://doi.org/10.1038/s41467-024-55670-4 and download the "Source data" file under Supplementary information (`41467_2024_55670_MOESM8_ESM.zip`; the same file is in the PMC Open Access copy, PMC11742687). Unzip it and open `fig3d.txt` (tab-separated). The values are in the last column, headed `Vout`: column H, rows 2–120 (cells H2:H120). Columns A–D hold the two EPSC traces of the same panel, and column G holds the times for `Vout`. `fig3d.csv` in this repository transcribes all of these columns, with the file row of each, so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2025-PMC11742687-10.1038--s41467-024-55670-4-threshold-circuit-output.git
   cd Nature-Communications-2025-PMC11742687-10.1038--s41467-024-55670-4-threshold-circuit-output
   ```
3. **Install.** You need Python 3. Then run:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState(5489)`. Its `random_sample()` doubles are bit-identical to MATLAB's `rand` after `rng('default')`, and the stream has not changed between NumPy versions. `replay.m` runs the same recipe in MATLAB or GNU Octave.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Fig. 3d source data, fig3d.txt, column 'Vout' (cells H2:H120, 119 rows)
   baseline: 113 of 113 equal 0.01 x rand, MATLAB default stream draws 4096-4214, at 3 significant figures
   pulses:   6 of 6 equal 5 (rows 94, 96, 98, 100, 102, 104)
   compare.csv has every cell

   113 of 113 baseline cells reproduced by the generator (119 of 119 Vout cells with the pulses).
   ```
   Success means the last line starts `113 of 113` and the exit status is 0. It also writes `compare.csv`, with the published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste this into a fresh MATLAB session. In GNU Octave, run it from this repository's folder, where the first branch loads MATLAB's start-up state from `mt19937_seed5489_state.txt`:
   ```matlab
   if exist('OCTAVE_VERSION', 'builtin')
     rand('state', load('mt19937_seed5489_state.txt'));   % Octave: MATLAB's start-up state
   else
     rng('default');                                      % MATLAB: Mersenne Twister, seed 5489
   end
   skipped = rand(4096, 1);         % draws 0-4095
   vout = 0.01 * rand(119, 1);      % the Vout column, file rows 2-120
   fprintf('%.3g\n', vout(1:5));
   ```
   It prints `0.00689`, `0.000505`, `0.00184`, `0.000457` and `0.00885`. These are cells H2 (`0.00689`), H3 (`5.05E-04`), H4 (`0.00184`), H5 (`4.57E-04`) and H6 (`0.00885`) of `fig3d.txt`.
6. **The other language.** `octave --no-gui replay.m` (or `replay` in MATLAB) ends with `113 of 113 baseline cells reproduced in MATLAB/Octave.`

## Dataset

`fig3d.txt` has three pairs of columns. `Time(s)` and `EPSC(nA)` (A–B, 45 rows) and a second `Time(s)` and `EPSC(nA)` (C–D, 41 rows) are the two EPSC traces of the upper part of Fig. 3d. `Time(s)` and `Vout` (G–H, 119 rows) are the circuit output of the lower part. Columns E–F are empty.

- Fig. 3 caption: "**d** Neuronal threshold triggering effect based on SMCD." The panel is labelled "No trigger" over the first trace and "Trigger" over the second.
- Results: "In addition, we have constructed a threshold-triggering circuit (Supplementary Fig. 10 and Supplementary Note 3) that generates voltage pulses with 110 ms width once EPSC current reaches the threshold, replicating the discharge behaviour of nociceptive neurons (Fig. 3d)." The threshold: "An activation threshold current of 427 nA was determined by calculating the 60% weight of the fitted EPSC fitted surface as a function of spikes frequency and quantity".
- Supplementary Note 3 (Supplementary Information PDF): "The circuit consists mainly of a voltage comparator (LM393) for threshold detection and a timer (NE555) for pulse generation. The EPSC of the SMCD is converted into a voltage signal through resistor R1 (3MΩ) and fed into the inverting input of the comparator."
- Transparent Peer Review file, the authors' response to Reviewer 3, comment 2, which introduced the panel as Figure R15: "In the experimental validation of this function, we applied continuous 7 spikes stimuli to the SMCD with amplitudes of 2V and 0.5V, respectively, and observed the voltage changes at the circuit output. The results are shown in Figure R15."
- Methods, Characterisations: "All electrical measurements were performed using a Keithley 4200 A semiconductor parameter analyser and Keithley 2400 at room temperature."
- Data availability: "Source data are provided as a Source Data file."
- No sentence of the article, the Supplementary Information or the response to reviewers says that the `Vout` trace was simulated or that noise was added to it. The words "simulate" and "simulation" in the article describe what the device imitates (for example "Nociceptor simulation of SMCD", the Fig. 3 title) and a separate Multiphysics simulation (Fig. 5b).

## Finding

The complete program, in the order of the draws (MATLAB; in GNU Octave load the start-up state as in "How to reproduce", step 5):

```matlab
rng('default');                       % MATLAB's start-up stream: Mersenne Twister, seed 5489
skipped = rand(4096, 1);              % draws 0-4095: not in the file

vout = 0.01 * rand(119, 1);           % Vout, file rows 2-120: draws 4096-4214, uniform on 0-0.01 V

pulse_rows = [94 96 98 100 102 104];  % the six rows where the second EPSC trace is above 427 nA
for k = 1:numel(pulse_rows)
  vout(pulse_rows(k) - 1) = 5;        % output pulse: 5 V
end

for k = 1:119
  fprintf('%.3g\n', vout(k));         % printed to 3 significant figures
end
```

- **Baseline:** uniform draws between 0 and 0.01 V. The file prints them to 3 significant figures; values below 0.001 are written in E notation (`5.05E-04`, `2.31E-06`).
- **Stream positions:** draws 4096–4214, one contiguous block in file order. Draws 0–4095 appear nowhere in the file (4096 = 64 × 64, the size of a `rand(64)` call, but nothing in the paper shows what used them).
- **Pulses:** the six `5` cells replace draws 4188, 4190, 4192, 4194, 4196 and 4198; the baseline continues at the next draw after each, so the pulses were written over a column that had already been generated. Each pulse is one row wide.
- **Derived values:** none. The EPSC columns and the time columns of `fig3d.txt` did not match any generator in the screen.
- The paper does not say that these values were simulated.

"How to reproduce" above shows how to run it and check it.

## Published vs generated values

The first rows, the rows around the pulses and the last rows, from `compare.csv`, which has all 119 cells with the full generated value and the difference. "Generated" is the program's value at the file's 3 significant figures.

<table>
<tr><th rowspan="2">file row (cell)</th><th rowspan="2">Time(s)</th><th rowspan="2">stream draw</th><th colspan="2">Vout</th></tr>
<tr><th>published</th><th>generated (3 significant figures)</th></tr>
<tr><td>2 (H2)</td><td>5.3563</td><td>4096</td><td>0.00689</td><td>0.00689</td></tr>
<tr><td>3 (H3)</td><td>5.41486</td><td>4097</td><td>5.05E-04</td><td>0.000505</td></tr>
<tr><td>4 (H4)</td><td>5.47345</td><td>4098</td><td>0.00184</td><td>0.00184</td></tr>
<tr><td>5 (H5)</td><td>5.53202</td><td>4099</td><td>4.57E-04</td><td>0.000457</td></tr>
<tr><td>6 (H6)</td><td>5.59059</td><td>4100</td><td>0.00885</td><td>0.00885</td></tr>
<tr><td colspan="5" align="center">(rows 7-90 in compare.csv)</td></tr>
<tr><td>91 (H91)</td><td>10.72217</td><td>4185</td><td>0.00619</td><td>0.00619</td></tr>
<tr><td>92 (H92)</td><td>10.78334</td><td>4186</td><td>0.00453</td><td>0.00453</td></tr>
<tr><td>93 (H93)</td><td>10.84455</td><td>4187</td><td>1.02E-04</td><td>0.000102</td></tr>
<tr><td>94 (H94)</td><td>10.90577</td><td>4188 (overwritten)</td><td>5</td><td>5 (set)</td></tr>
<tr><td>95 (H95)</td><td>10.967</td><td>4189</td><td>0.00602</td><td>0.00602</td></tr>
<tr><td>96 (H96)</td><td>11.02821</td><td>4190 (overwritten)</td><td>5</td><td>5 (set)</td></tr>
<tr><td>97 (H97)</td><td>11.08944</td><td>4191</td><td>0.00343</td><td>0.00343</td></tr>
<tr><td>98 (H98)</td><td>11.15065</td><td>4192 (overwritten)</td><td>5</td><td>5 (set)</td></tr>
<tr><td>99 (H99)</td><td>11.21182</td><td>4193</td><td>0.00702</td><td>0.00702</td></tr>
<tr><td>100 (H100)</td><td>11.27303</td><td>4194 (overwritten)</td><td>5</td><td>5 (set)</td></tr>
<tr><td>101 (H101)</td><td>11.30746</td><td>4195</td><td>5.51E-04</td><td>0.000551</td></tr>
<tr><td>102 (H102)</td><td>11.36867</td><td>4196 (overwritten)</td><td>5</td><td>5 (set)</td></tr>
<tr><td>103 (H103)</td><td>11.42987</td><td>4197</td><td>0.0065</td><td>0.0065</td></tr>
<tr><td>104 (H104)</td><td>11.49108</td><td>4198 (overwritten)</td><td>5</td><td>5 (set)</td></tr>
<tr><td>105 (H105)</td><td>11.55228</td><td>4199</td><td>0.00988</td><td>0.00988</td></tr>
<tr><td>106 (H106)</td><td>11.61348</td><td>4200</td><td>0.00125</td><td>0.00125</td></tr>
<tr><td colspan="5" align="center">(rows 107-116 in compare.csv)</td></tr>
<tr><td>117 (H117)</td><td>12.28673</td><td>4211</td><td>0.00419</td><td>0.00419</td></tr>
<tr><td>118 (H118)</td><td>12.34793</td><td>4212</td><td>2.31E-06</td><td>2.31e-06</td></tr>
<tr><td>119 (H119)</td><td>12.40913</td><td>4213</td><td>0.00149</td><td>0.00149</td></tr>
<tr><td>120 (H120)</td><td>12.47034</td><td>4214</td><td>0.00274</td><td>0.00274</td></tr>
</table>

## Fig. 3d compared with the source data

`make_overlays.py` reads Fig. 3 from the article PDF (one raster image), calibrates panel d on its own tick marks (time: ticks 6, 7, 11 and 12 s on the broken axis; EPSC: 200 and 600 nA; Vout: 0.0 and 5.0 V; about ±1 pixel, which is ±0.014 s, ±2.4 nA and ±0.04 V), measures the plotted marks, and pairs them with the file's values (`figure_comparison.csv`, `figure_points.csv`).

| element | file values | plotted | measured | agree | tolerance | largest difference |
|---|---|---|---|---|---|---|
| Vout pulses (file rows set to 5) | 6 | 6 | 6 | 6 | ±0.03 s, ±0.15 V | 0.009 s, 0.00 V |
| Vout baseline (generated cells) | 113 | 63 | 59 | 59 | inside the 0 V line (-0.17 to 0.13 V); 4 on the frame or break mark not measured | inside the line |
| EPSC trace 1 (teal) spike tops | 7 | 7 | 7 | 7 | ±8.0 nA | 2.1 nA |
| EPSC trace 2 (orange) spike tops | 7 | 7 | 7 | 7 | ±8.0 nA | 1.3 nA |

- **Vout pulses:** the panel's six pulses are at 10.897–11.486 s and 5.00 V; the file's are at 10.906–11.491 s and 5 V (largest difference 0.009 s). The panel even repeats the file's one short step: the fourth gap is 7 pixels instead of 9, as the file's 0.0956 s step from 11.27303 s to 11.36867 s is shorter than its 0.1224 s gaps.
- **Vout baseline:** the panel draws a line at 0 V, 6 pixels thick (−0.17 to 0.13 V). All 59 file baseline values measured (0.0001–0.0099 V) lie inside it; 4 more fall on the frame line or the break mark, where the line cannot be measured. At this scale the generated values look like a flat 0 V line.
- **EPSC:** all 14 spike tops agree within ±8 nA (largest difference 2.1 nA, under one pixel).
- The panel's x axis starts at 6 s, breaks between about 8.0 and 9.9 s and ends at 12 s, so Vout rows 2–12, 47–77 and 113–120 are not plotted.

## Figure overlays

The article's licence (CC BY-NC-ND 4.0) does not allow sharing adapted material, so the overlay on the published panel stays in the local `sources/` folder. The image below replots the source-data values with the positions measured from the published panel (black crosses); it contains no part of the published image. Red: the `Vout` cells `replay.py` reproduces; blue: the file's other values.

![Fig. 3d: the fig3d.txt values replotted, with the positions measured on the published panel](overlays/figure_3d_replot.png)

Fig. 3d of Liu et al. 2025 (CC BY-NC-ND 4.0): replotted from fig3d.txt, with positions measured from the published panel.

## Supporting observations (`python checks.py`)

1. **Baseline distribution.** The 113 baseline values lie between 2.31e-06 and 0.0099 V (mean 0.00476 V, SD 0.00291 V; a uniform distribution on 0–0.01 V has mean 0.005 and SD 0.00289). None is negative. All 14 values below 0.001 are in E notation and none of the others.
2. **Pulses and threshold.** The six `5` cells are at 10.90577, 11.02821, 11.15065, 11.27303, 11.36867 and 11.49108 s, exactly the times of the six samples of the second EPSC trace above 427 nA (474.77–563.41 nA). The first trace never exceeds 427 nA (maximum 233.70 nA) and has no pulse.
3. **Stimuli.** Each EPSC trace has 7 negative samples (the spikes; the second trace's are all −2099.21 nA to two decimals) and 7 spike tops. In the second trace the first top (415.16 nA) is below 427 nA and the next six are above, consistent with the response to reviewers: "the second pulse successfully exceeded the threshold, triggering the discharge."
4. **Pulse width.** Each pulse is a single row; the rows on both sides are baseline values 0.0344–0.0612 s away.
5. **Time column.** Rows 2–46 of the `Vout` times equal the first trace's 45 times and rows 71–111 the second trace's 41 times; rows 47–70 (8.02886–9.43677 s) and 112–120 (11.98071–12.47034 s) are in neither EPSC column. Both time columns share one short 0.03443 s step (11.27303 to 11.30746 s).
6. **Figure.** The published panel plots the file's values (the table above).
7. **Other source data.** The other 41 files of the source-data archive (326 columns) were screened with rngdetect 0.6.1 against 34,246 streams from 1,105 seeds; none matched (`screen/other_source_data_files.csv`).

## Earlier version

The panel first appeared as Figure R15 in the authors' response to Reviewer 3 (Transparent Peer Review file), with the circuit diagram as Figure R14; the response describes it as the result of "continuous 7 spikes stimuli". The response does not include the data file. The revised manuscript text quoted in the response is the sentence of the published Results quoted above.

## Not explained

- **Draws 0–4095.** The first value of the file is draw 4096 of the stream. The screen found no other column of the source-data archive that matches any stream (observation 7), so nothing in the files shows what used them.
- **The time column of `Vout`.** It matches the EPSC traces' times where they overlap, but has 24 rows between the traces (8.02886–9.43677 s) and 9 rows after the second (11.98071–12.47034 s) that are in neither EPSC column. Where those extra times come from is not explained.
- **Pulse width.** The Results describe "voltage pulses with 110 ms width"; in the file each pulse is one sample, and the samples on both sides of it, 0.034–0.061 s away, are baseline values.
- **The printed format** (three significant figures, E notation below 0.001) has not been matched to a particular program.

## Open checks

- Whether the authors' raw instrument file for Fig. 3d (Keithley or oscilloscope export) exists, and what it holds for the baseline.
- Whether other panels of the paper, in source data not supplied as text files, use the same stream.

## Technical notes

- MATLAB's `rand` after `rng('default')` and NumPy's `RandomState(5489).random_sample()` produce the same doubles (53-bit, from two 32-bit Mersenne Twister words each). Draw *k* uses words 2*k* and 2*k*+1 of the stream.
- `replay.py` compares each generated value, rounded to 3 significant figures, with the printed value; all 113 baseline cells are equal, with differences up to half a unit in the third significant figure (`compare.csv`, column `diff`).

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-17).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | , column 'Vout' | `np.random.seed(5489)`, then `0 + 0.01 * np.random.random_sample(4215)` | `rng('default')`, then `0 + 0.01 * rand(4215, 1)` | 4096–4214 | 113 of 113 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this description |
| `fig3d.csv` | transcription of `fig3d.txt` (all columns, file rows 2–120) |
| `replay.py` | regenerates `Vout` with NumPy, compares every cell, writes `compare.csv` |
| `replay.m` | the same recipe in MATLAB / GNU Octave |
| `mt19937_seed5489_state.txt` | MATLAB's start-up generator state, for Octave |
| `compare.csv` | published, generated and difference for each of the 119 `Vout` cells |
| `checks.py` | consistency checks that need no generator |
| `make_overlays.py` | reads the published Fig. 3d, writes `figure_points.csv`, `figure_comparison.csv` and the replot |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_points.csv`, `figure_comparison.csv` | marks measured on the published panel, and their agreement with the file |
| `overlays/figure_3d_replot.png` | the file's values replotted with the measured positions |
| `screen/other_source_data_files.csv` | rngdetect screen of the other 41 files of the source-data archive |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui replay.m
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "The authors are grateful for financial support from the National Science Fund for Distinguished Young Scholars of China (T2125005) (W.X.), the National Natural Science Foundation of China (623B2055) (L.J.), the National Key R&D Programme of China under grant NO. 2022YFE0198200, 2022YFA1204500, and 2022YFA1204504 (W.X.), the Shenzhen Science and Technology Project (JCYJ20210324121002008) (W.X.). the Natural Science Foundation of Tianjin (22JCYBJC01290, 23JCQNJC01440) (W.X.), the Key Project of Natural Science Foundation of Tianjin (22JCZDJC00120) (W.X.), the Fundamental Research Funds for the Central Universities, Nankai University (BEG124901, BEG124401) (W.X.), and the National Natural Science Foundation of China (62201290) (C.J.)."
